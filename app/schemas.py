from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Incoming request for the AI shopping assistant.
    """

    thread_id: str = Field(
        default="default",
        description="Conversation identifier."
    )

    message: str


class ChatResponse(BaseModel):
    response: str
