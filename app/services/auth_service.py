
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.settings import settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """
    Hashes a plain-text password using the recommended password algorithm.
    """
    return password_hash.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:
    """
    Verifies a plain-text password against its stored hash.
    """
    return password_hash.verify(password, hashed_password)


def create_access_token(customer_id: int) -> str:
    """
    Creates a signed JWT access token for a customer.
    """
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(customer_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> int:
    """
    Decodes and validates a JWT access token.

    Returns:
        The authenticated customer's ID.
    """
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )

    return int(payload["sub"])
