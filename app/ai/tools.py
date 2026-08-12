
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

TOOLS = {
    "get_products": get_products,
}
