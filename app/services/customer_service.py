
from typing import Any

from sqlalchemy.exc import IntegrityError

from app.repositories.customer_repository import CustomerRepository
from app.services.auth_service import (
    create_access_token,
    hash_password,
    verify_password,
)


class CustomerAlreadyExistsError(Exception):
    """Raised when a customer with the given email already exists."""


class InvalidCredentialsError(Exception):
    """Raised when customer authentication fails."""


class CustomerService:
    """
    Service responsible for customer-related business logic.
    """

    def __init__(self, repository: CustomerRepository):
        self.repository = repository

    def get_profile(
        self,
        customer_id: int,
    ) -> dict[str, Any] | None:
        """
        Returns the customer profile.
        """
        return self.repository.get_customer(customer_id)

    def register_customer(
        self,
        name: str,
        email: str,
        password: str,
    ) -> dict[str, Any]:
        """
        Registers a new customer.

        Checks email uniqueness and hashes the password
        before storing the customer in the database.
        """
        name = name.strip()
        email = email.strip().lower()

        existing_customer = self.repository.get_customer_by_email(
            email
        )

        if existing_customer is not None:
            raise CustomerAlreadyExistsError(
                "A customer with this email already exists."
            )

        hashed_password = hash_password(password)

        try:
            return self.repository.create_customer(
                name=name,
                email=email,
                hashed_password=hashed_password,
            )
        except IntegrityError as exc:
            # Handles a possible duplicate email caused by
            # concurrent registration requests.
            raise CustomerAlreadyExistsError(
                "A customer with this email already exists."
            ) from exc

    def authenticate_customer(
        self,
        email: str,
        password: str,
    ) -> dict[str, Any]:
        """
        Authenticates a customer and creates an access token.

        Returns the JWT access token and public customer profile.
        """
        email = email.strip().lower()

        credentials = self.repository.get_customer_credentials(
            email
        )

        if credentials is None:
            raise InvalidCredentialsError(
                "Invalid email or password."
            )

        password_is_valid = verify_password(
            password,
            credentials["hashed_password"],
        )

        if not password_is_valid:
            raise InvalidCredentialsError(
                "Invalid email or password."
            )

        access_token = create_access_token(
            customer_id=credentials["id"]
        )

        customer = self.repository.get_customer(
            credentials["id"]
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "customer": customer,
        }
