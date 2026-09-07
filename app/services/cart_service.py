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

        shipping_price = self._calculate_shipping(
            total_price
        )

        grand_total = total_price + shipping_price

        return {
            "customer_id": customer_id,
            "items": items,
            "total_items": total_items,
            "total_price": total_price,
            "shipping_price": shipping_price,
            "grand_total": grand_total,
        }

    def _calculate_shipping(
            self,
            total_price: float,
    ) -> float:
        """
        Calculates shipping cost.
        """

        if total_price == 0:
            return 0

        if total_price >= 2000:
            return 0

        return 15
