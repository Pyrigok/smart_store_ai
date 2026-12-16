
from decimal import Decimal

from app.repositories.cart_repository import CartRepository


class CartService:
    """
    Implements shopping cart business logic.
    """

    def __init__(self, repository: CartRepository):
        self.repository = repository

    def get_cart_summary(self, customer_id: int) -> dict:
        """
        Returns the customer's cart with calculated totals.
        """
        items = self.repository.get_cart(customer_id)

        total_items = sum(item["quantity"] for item in items)

        total_price = sum(
            (
                item["price"] * item["quantity"]
                for item in items
            ),
            Decimal("0.00"),
        )

        shipping_price = self._calculate_shipping(total_price)
        grand_total = total_price + shipping_price

        return {
            "customer_id": customer_id,
            "items": [
                {
                    **item,
                    "price": float(item["price"]),
                }
                for item in items
            ],
            "total_items": total_items,
            "total_price": float(total_price),
            "shipping_price": float(shipping_price),
            "grand_total": float(grand_total),
        }

    def add_item(
        self,
        customer_id: int,
        product_id: int,
        name: str,
        price: Decimal,
        quantity: int,
        stock: int,
    ) -> dict:
        """
        Adds a product to the cart without exceeding available stock.
        """
        if quantity <= 0:
            return {
                "error": "Quantity must be greater than zero."
            }

        if stock < 0:
            return {
                "error": "Invalid stock quantity."
            }

        items = self.repository.get_cart(customer_id)

        existing_item = next(
            (
                item
                for item in items
                if item["product_id"] == product_id
            ),
            None,
        )

        current_quantity = (
            existing_item["quantity"]
            if existing_item
            else 0
        )

        requested_total = current_quantity + quantity

        if requested_total > stock:
            available_to_add = max(stock - current_quantity, 0)

            return {
                "error": (
                    "Requested quantity exceeds available stock. "
                    f"Already in cart: {current_quantity}. "
                    f"Available to add: {available_to_add}. "
                    f"Stock: {stock}."
                )
            }

        self.repository.add_item(
            customer_id=customer_id,
            product_id=product_id,
            name=name,
            price=price,
            quantity=quantity,
        )

        return self.get_cart_summary(customer_id)

    def remove_item(
        self,
        customer_id: int,
        product_id: int,
    ) -> dict:
        """
        Removes a product from the customer's cart.
        """
        removed = self.repository.remove_item(
            customer_id=customer_id,
            product_id=product_id,
        )

        if not removed:
            return {
                "error": "Product not found in the cart."
            }

        return self.get_cart_summary(customer_id)

    def update_quantity(
        self,
        customer_id: int,
        product_id: int,
        quantity: int,
        stock: int,
    ) -> dict:
        """
        Updates cart quantity without exceeding available stock.
        """
        if quantity <= 0:
            return {
                "error": "Quantity must be greater than zero."
            }

        if stock < 0:
            return {
                "error": "Invalid stock quantity."
            }

        if quantity > stock:
            return {
                "error": (
                    "Requested quantity exceeds available stock. "
                    f"Available stock: {stock}."
                )
            }

        updated = self.repository.update_quantity(
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity,
        )

        if not updated:
            return {
                "error": "Product not found in the cart."
            }

        return self.get_cart_summary(customer_id)

    def clear_cart(self, customer_id: int) -> dict:
        """
        Removes all products from the customer's cart.
        """
        deleted_items = self.repository.clear_cart(customer_id)

        return {
            "deleted_items": deleted_items,
            **self.get_cart_summary(customer_id),
        }

    @staticmethod
    def _calculate_shipping(total_price: Decimal) -> Decimal:
        """
        Calculates shipping cost.

        Shipping is free for empty carts and orders
        worth 2000 or more.
        """
        if total_price == 0 or total_price >= Decimal("2000"):
            return Decimal("0.00")

        return Decimal("15.00")
