
from collections.abc import AsyncGenerator

import jwt
from app.database import AsyncSessionLocal
from app.repositories.customer_repository import CustomerRepository
from app.services.auth_service import decode_access_token
from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy.ext.asyncio import AsyncSession

bearer_scheme = HTTPBearer(auto_error=False)

customer_repository = CustomerRepository()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Provides an asynchronous database session per request.
    """
    async with AsyncSessionLocal() as session:
        yield session


def get_current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> dict:
    """
    Validates the JWT access token and returns the authenticated customer.

    Raises HTTP 401 if the token is missing, invalid, expired,
    or belongs to a customer that no longer exists.
    """
    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized_exception

    try:
        customer_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
        raise unauthorized_exception from None

    customer = customer_repository.get_customer(customer_id)

    if customer is None:
        raise unauthorized_exception

    return customer
