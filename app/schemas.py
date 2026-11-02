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
    """
    Response returned by the AI assistant.

    Either contains a regular assistant response
    or an interruption requiring customer input.
    """
    response: str | None = None

    interrupt: dict | None = None


class ResumeRequest(BaseModel):
    """
    Request to resume a paused conversation.
    """
    thread_id: str = Field(
        description="Identifier of the paused conversation."
    )

    customer_id: int = Field(
        default=1,
        description="Authenticated customer identifier."
    )

    language: str = Field(
        default="uk",
        description="Preferred language for the assistant."
    )

    approved: bool = Field(
        description="Whether the customer approves the purchase."
    )
