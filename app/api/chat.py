
import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    HumanMessage,
    ToolMessage,
)
from langgraph.types import Command

from app.ai.graph import build_graph
from app.ai.memory_service import MemoryService
from app.dependencies import get_current_customer
from app.schemas import ChatRequest, ChatResponse, ResumeRequest


router = APIRouter()
graph = build_graph()
logger = logging.getLogger(__name__)


def build_graph_config(
    request: ChatRequest | ResumeRequest,
    current_customer: dict,
) -> dict:
    """
    Builds LangGraph configuration using the authenticated customer ID.

    Namespaces thread IDs to prevent customers from accessing
    each other's conversation checkpoints.
    """
    customer_id = current_customer["id"]

    internal_thread_id = (
        f"customer-{customer_id}:{request.thread_id}"
    )

    return {
        "configurable": {
            "thread_id": internal_thread_id,
            "customer_id": customer_id,
            "language": request.language,
            "public_thread_id": request.thread_id,
        }
    }


def format_sse_event(
    data: dict,
    event: str | None = None,
) -> str:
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


def has_pending_interrupt(snapshot) -> bool:
    """
    Checks whether a conversation has an unresolved LangGraph interrupt.

    Returns False when the thread does not exist or has no pending
    interruption.
    """
    if snapshot is None:
        return False

    return any(
        task.interrupts
        for task in snapshot.tasks
    )


async def stream_graph_events(
    graph,
    graph_input: dict,
    config: dict,
):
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
                    "thread_id": config["configurable"].get(
                        "public_thread_id",
                        config["configurable"]["thread_id"],
                    ),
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

                # Only the latest AIMessage contains current tool calls.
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
                        event_name = (
                            "tool_error"
                            if message.status == "error"
                            else "tool_result"
                        )

                        yield format_sse_event(
                            {
                                "tool_call_id": message.tool_call_id,
                                "name": message.name,
                                "content": message.content,
                                "status": message.status,
                            },
                            event=event_name,
                        )


@router.post(
    "/agent",
    response_model=ChatResponse,
)
async def agent_chat(
    request: ChatRequest,
    current_customer: dict = Depends(get_current_customer),
):
    """
    Processes a regular AI assistant request.
    """
    config = build_graph_config(
        request,
        current_customer,
    )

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
    current_customer: dict = Depends(get_current_customer),
):
    """
    Streams the AI assistant response and tool lifecycle events.
    """
    graph = http_request.app.state.async_graph

    config = build_graph_config(
        request,
        current_customer,
    )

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
    current_customer: dict = Depends(get_current_customer),
):
    """
    Resumes an interrupted asynchronous agent execution.

    Only conversations with a pending interrupt can be resumed.
    """
    graph = http_request.app.state.async_graph

    config = build_graph_config(
        request,
        current_customer,
    )

    snapshot = await graph.aget_state(config)

    if not has_pending_interrupt(snapshot):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No pending interruption found for this conversation.",
        )

    async def generate():
        try:
            async for sse_event in stream_graph_events(
                graph,
                Command(resume=request.approved),
                config,
            ):
                yield sse_event

            state = await graph.aget_state(config)

            has_interrupt = False

            for task in state.tasks:
                for interrupt in task.interrupts:
                    has_interrupt = True

                    yield format_sse_event(
                        interrupt.value,
                        event="interrupt",
                    )

            result_status = (
                "interrupted" if has_interrupt else "completed"
            )

            yield format_sse_event(
                {"status": result_status},
                event="done",
            )

        except Exception:
            logger.exception(
                "Error during agent SSE resume streaming"
            )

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
async def get_history(
    thread_id: str,
    current_customer: dict = Depends(get_current_customer),
):
    """
    Returns conversation history for the authenticated customer.
    """
    internal_thread_id = (
        f"customer-{current_customer['id']}:{thread_id}"
    )

    messages = MemoryService.get_messages(internal_thread_id)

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
async def get_thread_info(
    thread_id: str,
    current_customer: dict = Depends(get_current_customer),
):
    """
    Returns metadata for the authenticated customer's thread.
    """
    internal_thread_id = (
        f"customer-{current_customer['id']}:{thread_id}"
    )

    metadata = MemoryService.get_metadata(internal_thread_id)

    return {
        "thread_id": thread_id,
        "messages_count": MemoryService.messages_count(
            internal_thread_id
        ),
        "metadata": metadata,
    }


@router.get("/agent/checkpoints/{thread_id}")
async def get_checkpoints(
    thread_id: str,
    current_customer: dict = Depends(get_current_customer),
):
    """
    Returns checkpoint history for the authenticated customer's thread.
    """
    internal_thread_id = (
        f"customer-{current_customer['id']}:{thread_id}"
    )

    history = MemoryService.get_history(internal_thread_id)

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
async def resume_agent(
    request: ResumeRequest,
    current_customer: dict = Depends(get_current_customer),
):
    """
    Resumes an interrupted synchronous agent execution.

    Only conversations with a pending interrupt can be resumed.
    """
    config = build_graph_config(
        request,
        current_customer,
    )

    snapshot = graph.get_state(config)

    if not has_pending_interrupt(snapshot):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No pending interruption found for this conversation.",
        )

    result = graph.invoke(
        Command(resume=request.approved),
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