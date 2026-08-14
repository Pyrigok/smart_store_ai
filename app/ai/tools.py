
def get_products():
    """Get the list of all products in the store."""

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

def get_product(product_id: int):
    """Get a product by its ID."""

    products = get_products()

    for product in products:
        if product["id"] == product_id:
            return product

    return {
        "error": f"Product {product_id} not found"
    }


TOOLS = {
    "get_products": get_products,
    "get_product": get_product,
}
