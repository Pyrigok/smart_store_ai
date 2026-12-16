
from decimal import Decimal
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert

from app.database import SyncSessionLocal
from app.models.cart_item import CartItem


class CartRepository:
    """
    Repository responsible for managing shopping cart data
    stored in PostgreSQL.
    """

    def get_cart(
        self,
        customer_id: int,
    ) -> list[dict[str, Any]]:
        """
        Returns all cart items belonging to the specified customer.
        """
        with SyncSessionLocal() as session:
            statement = (
                select(CartItem)
                .where(CartItem.customer_id == customer_id)
                .order_by(CartItem.id)
            )

            cart_items = session.scalars(statement).all()

            return [
                {
                    "product_id": item.product_id,
                    "name": item.name,
                    "price": item.price,
                    "quantity": item.quantity,
                }
                for item in cart_items
            ]

    def add_item(
        self,
        customer_id: int,
        product_id: int,
        name: str,
        price: Decimal,
        quantity: int,
    ) -> None:
        """
        Adds a product to the cart.

        If the product already exists in the customer's cart,
        its quantity is increased atomically.
        """
        with SyncSessionLocal() as session:
            statement = insert(CartItem).values(
                customer_id=customer_id,
                product_id=product_id,
                name=name,
                price=price,
                quantity=quantity,
            )

            statement = statement.on_conflict_do_update(
                constraint="uq_cart_items_customer_product",
                set_={
                    "name": statement.excluded.name,
                    "price": statement.excluded.price,
                    "quantity": (
                        CartItem.quantity
                        + statement.excluded.quantity
                    ),
                },
            )

            session.execute(statement)
            session.commit()

    def remove_item(
        self,
        customer_id: int,
        product_id: int,
    ) -> bool:
        """
        Removes a product from the customer's cart.

        Returns True if an item was deleted.
        """
        with SyncSessionLocal() as session:
            statement = (
                delete(CartItem)
                .where(
                    CartItem.customer_id == customer_id,
                    CartItem.product_id == product_id,
                )
            )

            result = session.execute(statement)
            session.commit()

            return result.rowcount > 0

    def update_quantity(
        self,
        customer_id: int,
        product_id: int,
        quantity: int,
    ) -> bool:
        """
        Updates the quantity of a product in the customer's cart.

        Returns True if an item was updated.
        """
        with SyncSessionLocal() as session:
            statement = (
                update(CartItem)
                .where(
                    CartItem.customer_id == customer_id,
                    CartItem.product_id == product_id,
                )
                .values(quantity=quantity)
            )

            result = session.execute(statement)
            session.commit()

            return result.rowcount > 0

    def clear_cart(
        self,
        customer_id: int,
    ) -> int:
        """
        Removes all items belonging to the specified customer.

        Returns the number of deleted items.
        """
        with SyncSessionLocal() as session:
            statement = delete(CartItem).where(
                CartItem.customer_id == customer_id
            )

            result = session.execute(statement)
            session.commit()

            return result.rowcount
