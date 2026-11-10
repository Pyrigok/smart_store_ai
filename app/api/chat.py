import logging

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
import json
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage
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

    # Check whether the graph was interrupted.
    state = await graph.aget_state(config)

    has_interrupt = False

    for task in state.tasks:
        for interrupt in task.interrupts:
            has_interrupt = True

            yield (
                f"event: interrupt\n"
                f"data: {json.dumps(interrupt.value, ensure_ascii=False)}\n\n"
            )

    # Notify the client that the stream has finished.
    status = "interrupted" if has_interrupt else "completed"

    yield (
        f"event: done\n"
        f"data: {json.dumps({'status': status}, ensure_ascii=False)}\n\n"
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
            async for message_chunk, metadata in graph.astream(
                    {
                        "messages": [
                            HumanMessage(content=request.message)
                        ]
                    },
                    config=config,
                    stream_mode="messages",
            ):
                if isinstance(message_chunk, AIMessageChunk):
                    if message_chunk.tool_call_chunks:
                        continue

                    content = message_chunk.content

                    if isinstance(content, str) and content:
                        yield format_sse_event({"content": content})

            # Check whether the graph was interrupted.
            state = await graph.aget_state(config)

            has_interrupt = False

            for task in state.tasks:
                for interrupt in task.interrupts:
                    has_interrupt = True

                    yield format_sse_event(interrupt.value, event="interrupt")

            status = "interrupted" if has_interrupt else "completed"

            yield format_sse_event({"status": status}, event="done")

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
            async for message_chunk, metadata in graph.astream(
                    Command(resume=request.approved),
                    config=config,
                    stream_mode="messages",
            ):
                if isinstance(message_chunk, AIMessageChunk):
                    if message_chunk.tool_call_chunks:
                        continue

                    content = message_chunk.content

                    if isinstance(content, str) and content:
                        yield format_sse_event({"content": content})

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
