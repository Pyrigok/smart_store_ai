from app.repositories.customer_repository import CustomerRepository
from app.services.customer_service import CustomerService


repository = CustomerRepository()
service = CustomerService(repository=repository)


print("Customer 42:")
print(service.get_profile(42))

print("\nCustomer 999:")
print(service.get_profile(999))