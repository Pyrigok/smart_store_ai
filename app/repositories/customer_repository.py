from typing import Any


CUSTOMERS = {
    1: {
        "id": 1,
        "name": "John Smith",
        "email": "john@example.com",
        "loyalty_level": "Silver",
        "bonus_points": 320,
    },
    42: {
        "id": 42,
        "name": "Vasyl Pyrih",
        "email": "vasyl@example.com",
        "loyalty_level": "Gold",
        "bonus_points": 1580,
    },
    99: {
        "id": 99,
        "name": "Emily Johnson",
        "email": "emily@example.com",
        "loyalty_level": "Platinum",
        "bonus_points": 7420,
    },
}


class CustomerRepository:
    """
    Repository responsible for retrieving customer data.

    This class currently uses an in-memory dictionary but will
    later be replaced with a PostgreSQL implementation.
    """

    def get_customer(
        self,
        customer_id: int,
    ) -> dict[str, Any] | None:
        """
        Returns customer information by ID.
        """

        return CUSTOMERS.get(customer_id)
