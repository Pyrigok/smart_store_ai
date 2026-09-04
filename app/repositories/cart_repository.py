from typing import Any


CARTS = {
    42: [
        {
            "product_id": 2,
            "name": "Dell XPS",
            "price": 1800,
            "quantity": 1,
        },
        {
            "product_id": 3,
            "name": "Logitech MX Master 3",
            "price": 150,
            "quantity": 2,
        },
        {
            "product_id": 4,
            "name": "Apple Magic Keyboard",
            "price": 180,
            "quantity": 1,
        },
    ],
    99: [
        {
            "product_id": 1,
            "name": "MacBook Pro",
            "price": 2500,
            "quantity": 1,
        }
    ],
    1: [],
}


class CartRepository:
    """
    Repository responsible for retrieving shopping cart data.

    This implementation uses an in-memory dictionary and will later
    be replaced by PostgreSQL.
    """

    def get_cart(
        self,
        customer_id: int,
    ) -> list[dict[str, Any]]:
        """
        Returns all cart items for the specified customer.
        """

        return CARTS.get(customer_id, [])
