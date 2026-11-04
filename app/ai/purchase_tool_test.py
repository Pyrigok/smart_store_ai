from app.ai.tools import purchase_product

print("Existing product:")
print(purchase_product.invoke({"product_id": 2}))

print("\nMissing product:")
print(purchase_product.invoke({"product_id": 999}))
