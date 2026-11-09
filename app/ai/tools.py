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
    Get a product by its ID.
    """

    products = get_products()

    for product in products:
        if product["id"] == product_id:
            return product

    return {
        "error": f"Product {product_id} not found"
    }

@tool
def check_stock(product_id: int):
    """
    Checks the current stock quantity for a product.

    This tool is intentionally separate from get_product()
    so that the agent can perform multiple tool calls when
    answering a single user request.
    """

    products = get_products()

    for product in products:
        if product["id"] == product_id:
            return {
                "product_id": product_id,
                "name": product["name"],
                "stock": product["stock"],
            }

    return {
        "error": f"Product {product_id} not found"
    }

@tool
def calculate_discount(product_id: int):
    """
    Calculates a sample discount for a product.

    This tool is used to demonstrate multi-step reasoning
    where the result of one operation may be followed by
    another tool call.
    """

    products = get_products()

    for product in products:
        if product["id"] == product_id:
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

    return {
        "error": f"Product {product_id} not found"
    }

@tool
def purchase_product(product_id: int):
    """
    Processes a purchase request after customer approval.

    This is currently a demo implementation.
    It does not perform an actual payment or create an order.
    """
    product = get_product.invoke({"product_id": product_id})

    if "error" in product:
        return product

    return {
        "product_id": product["id"],
        "product_name": product["name"],
        "price": product["price"],
        "status": "approved",
        "message": "Customer approved the purchase request. "
                   "No actual payment or order was created.",
    }


@tool
def get_customer_profile(config: RunnableConfig):
    """
    Returns the authenticated customer's profile.

    Customer ID is taken from RunnableConfig rather than from
    the language model.
    """
    runtime = get_runtime_config(config)

    customer = customer_service.get_profile(
        runtime.customer_id
    )

    if customer is None:
        return {"error": "Customer not found."}

    return customer

@tool
def get_cart(config: RunnableConfig):
    """
    Returns the authenticated customer's shopping cart.
    """

    runtime = get_runtime_config(config)

    return cart_service.get_cart_summary(
        runtime.customer_id
    )


TOOLS = {
    "get_product": get_product,
    "check_stock": check_stock,
    "calculate_discount": calculate_discount,
    "get_current_customer": get_current_customer,
    "get_customer_profile": get_customer_profile,
    "get_cart": get_cart,
    "purchase_product": purchase_product,
}
