from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Incoming request for the AI shopping assistant.
    """

    thread_id: str = Field(
        default="default",
        description="Conversation identifier."
    )

    customer_id: int = Field(
        default=1,
        description="Authenticated customer identifier."
    )

    language: str = Field(
        default="uk",
        description="Preferred language for the assistant."
    )

    message: str = Field(
        description="User message sent to the AI assistant."
    )


class ChatResponse(BaseModel):
    response: str
