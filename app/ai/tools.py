from langchain_core.tools import tool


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


TOOLS = {
    # "get_products": get_products,
    "get_product": get_product,
    "check_stock": check_stock,
    "calculate_discount": calculate_discount,
}
