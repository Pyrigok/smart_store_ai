from app.repositories.cart_repository import CartRepository
from app.services.cart_service import CartService


repository = CartRepository()
service = CartService(repository)


print("Customer 42")
print(service.get_cart_summary(42))

print("\nCustomer 99")
print(service.get_cart_summary(99))

print("\nCustomer 1")
print(service.get_cart_summary(1))
