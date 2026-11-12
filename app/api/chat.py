import logging

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
import json
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage
from langgraph.types import Command

from app.ai.graph import build_graph
from app.ai.memory_service import MemoryService
from app.schemas import ChatRequest, ChatResponse, ResumeRequest

router = APIRouter()
graph = build_graph()
logger = logging.getLogger(__name__)


def format_sse_event(data: dict, event: str | None = None) -> str:
    """
    Formats data into a Server-Sent Event (SSE) message.

    Args:
        data: Payload to send to the client.
        event: Optional SSE event name.

    Returns:
        A properly formatted SSE message.
    """
    event_line = f"event: {event}\n" if event else ""

    return (
        f"{event_line}"
        f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
    )


def get_last_ai_message(messages):
    """
    Returns the last AIMessage from the conversation history.
    """

    for message in reversed(messages):
        if isinstance(message, AIMessage):
            return message

    raise RuntimeError("AIMessage not found.")


def get_task_messages(task_data: dict) -> list:
    """Extract messages from a LangGraph task input or result."""
    if not isinstance(task_data, dict):
        return []

    messages = task_data.get("messages", [])

    return messages if isinstance(messages, list) else []


async def stream_graph_events(graph, graph_input: dict, config: dict):
    """
    Stream agent events and convert LangGraph output into SSE events.

    Messages mode provides text chunks and metadata.
    Tasks mode provides tool execution lifecycle events.
    """
    emitted_metadata = set()

    async for mode, event in graph.astream(
        graph_input,
        config=config,
        stream_mode=["messages", "tasks"],
    ):
        if mode == "messages":
            message_chunk, metadata = event

            # Emit metadata once for each node/step combination.
            if isinstance(metadata, dict):
                metadata_payload = {
                    "thread_id": metadata.get("thread_id", config["configurable"]["thread_id"]),
                    "node": metadata.get("langgraph_node"),
                    "step": metadata.get("langgraph_step"),
                }

                metadata_key = (
                    metadata_payload["thread_id"],
                    metadata_payload["node"],
                    metadata_payload["step"],
                )

                if metadata_key not in emitted_metadata:
                    emitted_metadata.add(metadata_key)

                    yield format_sse_event(
                        metadata_payload,
                        event="metadata",
                    )

            # Stream only actual assistant text.
            if isinstance(message_chunk, AIMessageChunk):
                content = message_chunk.content

                if isinstance(content, str) and content:
                    yield format_sse_event(
                        {"content": content},
                        event="message",
                    )

        elif mode == "tasks":
            # We are interested only in the ToolNode lifecycle.
            if event.get("name") != "tools":
                continue

            # ToolNode started: inspect the tool calls it received.
            if "input" in event:
                messages = get_task_messages(event["input"])

                # Only the latest AIMessage contains the current tool calls.
                for message in reversed(messages):
                    if isinstance(message, AIMessage):
                        for tool_call in message.tool_calls:
                            yield format_sse_event(
                                {
                                    "tool_call_id": tool_call["id"],
                                    "name": tool_call["name"],
                                    "arguments": tool_call["args"],
                                },
                                event="tool_start",
                            )

                        break

            # ToolNode completed: extract its ToolMessage results.
            if "result" in event:
                messages = get_task_messages(event["result"])

                for message in messages:
                    if isinstance(message, ToolMessage):
                        yield format_sse_event(
                            {
                                "tool_call_id": message.tool_call_id,
                                "name": message.name,
                                "content": message.content,
                            },
                            event="tool_result",
                        )


@router.post(
    "/agent",
    response_model=ChatResponse,
)
async def agent_chat(request: ChatRequest):
    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "customer_id": request.customer_id,
            "language": request.language,
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content=request.message)
            ]
        },
        config=config,
    )

    interrupts = result.get("__interrupt__", [])

    if interrupts:
        return ChatResponse(
            interrupt=interrupts[0].value
        )

    last_ai = get_last_ai_message(result["messages"])

    return ChatResponse(
        response=last_ai.content
    )


@router.post("/agent/stream")
async def agent_chat_stream(
    request: ChatRequest,
    http_request: Request,
):
    graph = http_request.app.state.async_graph

    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "customer_id": request.customer_id,
            "language": request.language,
        }
    }

    async def generate():
        try:
            async for sse_event in stream_graph_events(
                    graph,
                    {
                        "messages": [
                            HumanMessage(content=request.message)
                        ]
                    },
                    config,
            ):
                yield sse_event

            # Check whether the graph was interrupted.
            state = await graph.aget_state(config)

            has_interrupt = False

            for task in state.tasks:
                for interrupt in task.interrupts:
                    has_interrupt = True

                    yield format_sse_event(
                        interrupt.value,
                        event="interrupt",
                    )

            status = "interrupted" if has_interrupt else "completed"

            yield format_sse_event(
                {"status": status},
                event="done",
            )

        except Exception:
            logger.exception("Error during agent SSE streaming")

            yield format_sse_event(
                {"message": "Не вдалося обробити запит"},
                event="error",
            )

            yield format_sse_event(
                {"status": "error"},
                event="done",
            )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
    )


@router.post("/agent/stream/resume")
async def resume_agent_stream(
    request: ResumeRequest,
    http_request: Request,
):
    graph = http_request.app.state.async_graph

    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "customer_id": request.customer_id,
            "language": request.language,
        }
    }

    async def generate():
        try:
            async for sse_event in stream_graph_events(
                graph,
                Command(resume=request.approved),
                config,
            ):
                yield sse_event

            # Check whether the graph was interrupted again.
            state = await graph.aget_state(config)

            has_interrupt = False

            for task in state.tasks:
                for interrupt in task.interrupts:
                    has_interrupt = True

                    yield format_sse_event(
                        interrupt.value,
                        event="interrupt",
                    )

            status = "interrupted" if has_interrupt else "completed"

            yield format_sse_event(
                {"status": status},
                event="done",
            )

        except Exception:
            logger.exception("Error during agent SSE resume streaming")

            yield format_sse_event(
                {"message": "Не вдалося обробити запит"},
                event="error",
            )

            yield format_sse_event(
                {"status": "error"},
                event="done",
            )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
    )


@router.get("/agent/history/{thread_id}")
async def get_history(thread_id: str):
    """
    Returns conversation history for a thread.
    """

    messages = MemoryService.get_messages(thread_id)

    history = []

    for message in messages:
        history.append(
            {
                "type": type(message).__name__,
                "content": message.content,
            }
        )

    return {
        "thread_id": thread_id,
        "messages": history,
    }


@router.get("/agent/thread/{thread_id}")
async def get_thread_info(thread_id: str):

    metadata = MemoryService.get_metadata(thread_id)

    return {
        "thread_id": thread_id,
        "messages_count": MemoryService.messages_count(thread_id),
        "metadata": metadata,
    }


@router.get("/agent/checkpoints/{thread_id}")
async def get_checkpoints(thread_id: str):

    history = MemoryService.get_history(thread_id)

    return [
        {
            "step": snapshot.metadata["step"],
            "messages": len(snapshot.values["messages"]),
            "next": list(snapshot.next),
        }
        for snapshot in history
    ]

@router.post(
    "/agent/resume",
    response_model=ChatResponse,
)
async def resume_agent(request: ResumeRequest):

    config = {
        "configurable": {
            "thread_id": request.thread_id,
            "customer_id": request.customer_id,
            "language": request.language,
        }
    }

    result = graph.invoke(
        Command(resume=request.approved),
        config=config,
    )

    # Check whether the graph was interrupted again.
    interrupts = result.get("__interrupt__", [])

    if interrupts:
        return ChatResponse(
            interrupt=interrupts[0].value
        )

    last_ai = get_last_ai_message(result["messages"])

    return ChatResponse(
        response=last_ai.content
    )
