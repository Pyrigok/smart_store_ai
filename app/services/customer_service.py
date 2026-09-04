from typing import Any

from app.repositories.customer_repository import CustomerRepository


class CustomerService:
    """
    Service responsible for customer-related business logic.
    """

    def __init__(self, repository: CustomerRepository):
        self.repository = repository

    def get_profile(self, customer_id: int) -> dict[str, Any] | None:
        """
        Returns the customer profile.
        """
        return self.repository.get_customer(customer_id)
