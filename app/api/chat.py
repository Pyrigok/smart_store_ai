from fastapi import APIRouter

from app.ai.service import AIService
from app.schemas import ChatRequest, ChatResponse

router = APIRouter()

service = AIService()


@router.post(
    "/chat",
    response_model=ChatResponse
)
async def chat(request: ChatRequest):
    answer = service.ask(request.message)
    return ChatResponse(
        response=answer
    )
