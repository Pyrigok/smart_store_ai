from fastapi import APIRouter
from langchain_core.messages import AIMessage, HumanMessage

from app.ai.graph import build_graph
from app.ai.memory_service import MemoryService
from app.schemas import ChatRequest, ChatResponse

router = APIRouter()
graph = build_graph()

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
                HumanMessage(
                    content=request.message
                )
            ]
        },
        config=config,
    )

    last_ai = get_last_ai_message(result["messages"])

    return ChatResponse(response=last_ai.content)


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
