
from decimal import Decimal

from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig

from app.ai.config import get_runtime_config
from app.repositories.cart_repository import CartRepository
from app.repositories.customer_repository import CustomerRepository
from app.services.cart_service import CartService
from app.services.customer_service import CustomerService


customer_repository = CustomerRepository()
cart_repository = CartRepository()

customer_service = CustomerService(customer_repository)
cart_service = CartService(cart_repository)


def _get_authenticated_customer_id(
    config: RunnableConfig,
) -> int:
    """
    Returns the authenticated customer's ID from runtime configuration.
    """
    runtime = get_runtime_config(config)

    if runtime.customer_id is None:
        raise ValueError("Authenticated customer is required.")

    return runtime.customer_id


def _find_product(product_id: int) -> dict | None:
    """
    Finds a product in the current product catalog.
    """
    for product in get_products():
        if product["id"] == product_id:
            return product

    return None


@tool
def get_current_customer(config: RunnableConfig):
    """
    Returns information about the authenticated customer.
    """
    runtime = get_runtime_config(config)

    return {
        "customer_id": runtime.customer_id,
        "language": runtime.language,
    }


def get_products():
    """
    Returns the current demo product catalog.
    """
    return [
        {
            "id": 1,
            "name": "MacBook Pro",
            "price": 2500,
            "stock": 4,
        },
        {
            "id": 2,
            "name": "Dell XPS",
            "price": 1800,
            "stock": 8,
        },
        {
            "id": 3,
            "name": "Logitech MX Master",
            "price": 120,
            "stock": 14,
        },
    ]


@tool
def get_product(product_id: int):
    """
    Gets a product by its ID.
    """
    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    return product


@tool
def check_stock(product_id: int):
    """
    Checks the current stock quantity for a product.
    """
    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    return {
        "product_id": product_id,
        "name": product["name"],
        "stock": product["stock"],
    }


@tool
def calculate_discount(product_id: int):
    """
    Calculates a sample discount for a product.
    """
    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    price = product["price"]

    if price >= 2000:
        discount = 15
    elif price >= 1000:
        discount = 10
    else:
        discount = 5

    discounted_price = price * (1 - discount / 100)

    return {
        "product_id": product_id,
        "original_price": price,
        "discount_percent": discount,
        "discounted_price": round(discounted_price, 2),
    }


@tool
def purchase_product(product_id: int):
    """
    Processes a purchase request after customer approval.

    This is currently a demo implementation.
    It does not perform an actual payment or create an order.
    """
    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    return {
        "product_id": product["id"],
        "product_name": product["name"],
        "price": product["price"],
        "status": "approved",
        "message": (
            "Customer approved the purchase request. "
            "No actual payment or order was created."
        ),
    }


@tool
def get_customer_profile(config: RunnableConfig):
    """
    Returns the authenticated customer's profile.

    Customer ID is taken from RunnableConfig rather than from
    the language model.
    """
    customer_id = _get_authenticated_customer_id(config)

    customer = customer_service.get_profile(customer_id)

    if customer is None:
        return {
            "error": "Customer not found."
        }

    return customer


@tool
def get_cart(config: RunnableConfig):
    """
    Returns the authenticated customer's shopping cart.
    """
    customer_id = _get_authenticated_customer_id(config)

    return cart_service.get_cart_summary(customer_id)


@tool
def add_to_cart(
    product_id: int,
    quantity: int,
    config: RunnableConfig,
):
    """
    Adds a product to the authenticated customer's shopping cart.

    If the product already exists, its quantity is increased.
    The total cart quantity cannot exceed available stock.
    Product name and price are taken from the product catalog.
    """
    customer_id = _get_authenticated_customer_id(config)

    if quantity <= 0:
        return {
            "error": "Quantity must be greater than zero."
        }

    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    return cart_service.add_item(
        customer_id=customer_id,
        product_id=product["id"],
        name=product["name"],
        price=Decimal(str(product["price"])),
        quantity=quantity,
        stock=product["stock"],
    )



@tool
def remove_from_cart(
    product_id: int,
    config: RunnableConfig,
):
    """
    Removes a product from the authenticated customer's cart.
    """
    customer_id = _get_authenticated_customer_id(config)

    return cart_service.remove_item(
        customer_id=customer_id,
        product_id=product_id,
    )


@tool
def update_cart_quantity(
    product_id: int,
    quantity: int,
    config: RunnableConfig,
):
    """
    Sets the quantity of a product in the authenticated customer's cart.

    The requested quantity cannot exceed available stock.
    """
    customer_id = _get_authenticated_customer_id(config)

    if quantity <= 0:
        return {
            "error": "Quantity must be greater than zero."
        }

    product = _find_product(product_id)

    if product is None:
        return {
            "error": f"Product {product_id} not found."
        }

    return cart_service.update_quantity(
        customer_id=customer_id,
        product_id=product_id,
        quantity=quantity,
        stock=product["stock"],
    )


@tool
def clear_cart(config: RunnableConfig):
    """
    Removes all products from the authenticated customer's cart.
    """
    customer_id = _get_authenticated_customer_id(config)

    return cart_service.clear_cart(customer_id)


TOOLS = {
    "get_product": get_product,
    "check_stock": check_stock,
    "calculate_discount": calculate_discount,
    "get_current_customer": get_current_customer,
    "get_customer_profile": get_customer_profile,
    "get_cart": get_cart,
    "add_to_cart": add_to_cart,
    "remove_from_cart": remove_from_cart,
    "update_cart_quantity": update_cart_quantity,
    "clear_cart": clear_cart,
    "purchase_product": purchase_product,
}
