
from typing import Any

from sqlalchemy import select

from app.database import SyncSessionLocal
from app.models.customer import Customer


class CustomerRepository:
    """
    Repository responsible for managing customer data in PostgreSQL.
    """

    def get_customer(
        self,
        customer_id: int,
    ) -> dict[str, Any] | None:
        """
        Returns customer profile information by ID.
        """
        with SyncSessionLocal() as session:
            statement = select(Customer).where(
                Customer.id == customer_id
            )

            customer = session.scalar(statement)

            if customer is None:
                return None

            return self._to_public_dict(customer)

    def get_customer_by_email(
        self,
        email: str,
    ) -> dict[str, Any] | None:
        """
        Returns customer profile information by email.
        """
        with SyncSessionLocal() as session:
            statement = select(Customer).where(
                Customer.email == email
            )

            customer = session.scalar(statement)

            if customer is None:
                return None

            return self._to_public_dict(customer)

    def get_customer_credentials(
        self,
        email: str,
    ) -> dict[str, Any] | None:
        """
        Returns customer authentication data by email.
        """
        with SyncSessionLocal() as session:
            statement = select(Customer).where(
                Customer.email == email
            )

            customer = session.scalar(statement)

            if customer is None:
                return None

            return {
                "id": customer.id,
                "email": customer.email,
                "hashed_password": customer.hashed_password,
            }

    def create_customer(
            self,
            name: str,
            email: str,
            hashed_password: str,
    ) -> dict[str, Any]:
        """
        Creates a customer record in PostgreSQL.

        Returns the created customer's public profile.
        """
        with SyncSessionLocal() as session:
            customer = Customer(
                name=name,
                email=email,
                hashed_password=hashed_password,
            )

            session.add(customer)
            session.commit()
            session.refresh(customer)

            return self._to_public_dict(customer)

    @staticmethod
    def _to_public_dict(customer: Customer) -> dict[str, Any]:
        """
        Converts a Customer ORM instance into a public dictionary.

        Excludes sensitive authentication data.
        """
        return {
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "loyalty_level": customer.loyalty_level,
            "bonus_points": customer.bonus_points,
        }
