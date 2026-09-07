from typing import Any

from app.repositories.cart_repository import CartRepository


class CartService:
    """
    Service responsible for shopping cart business logic.
    """

    def __init__(self, repository: CartRepository):
        self.repository = repository

    def get_cart_summary(
        self,
        customer_id: int,
    ) -> dict[str, Any]:
        """
        Returns cart items together with calculated totals.
        """

        items = self.repository.get_cart(customer_id)

        total_items = sum(
            item["quantity"]
            for item in items
        )

        total_price = sum(
            item["price"] * item["quantity"]
            for item in items
        )

        return {
            "customer_id": customer_id,
            "items": items,
            "total_items": total_items,
            "total_price": total_price,
        }
