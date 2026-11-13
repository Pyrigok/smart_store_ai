
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    """Request body for customer registration."""

    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    """Request body for customer authentication."""

    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class CustomerPublic(BaseModel):
    """Public customer profile."""

    id: int
    name: str
    email: str
    loyalty_level: str
    bonus_points: int


class TokenResponse(BaseModel):
    """Authentication response containing an access token."""

    access_token: str
    token_type: str
    customer: CustomerPublic


class ChatRequest(BaseModel):
    """Incoming request for the AI shopping assistant."""

    thread_id: str = Field(
        default="default",
        description="Conversation identifier.",
    )

    language: str = Field(
        default="uk",
        description="Preferred language for the assistant.",
    )

    message: str = Field(
        min_length=1,
        description="User message sent to the AI assistant.",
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
    """Request to resume a paused conversation."""

    thread_id: str = Field(
        description="Identifier of the paused conversation.",
    )

    language: str = Field(
        default="uk",
        description="Preferred language for the assistant.",
    )

    approved: bool = Field(
        description="Whether the customer approves the purchase.",
    )
