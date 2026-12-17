
from app.repositories.customer_repository import CustomerRepository
from app.schemas import (
    CustomerPublic,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services.customer_service import (
    CustomerAlreadyExistsError,
    CustomerService,
    InvalidCredentialsError,
)
from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/auth", tags=["Authentication"])

customer_repository = CustomerRepository()
customer_service = CustomerService(customer_repository)


@router.post(
    "/register",
    response_model=CustomerPublic,
    status_code=status.HTTP_201_CREATED,
)
def register_customer(request: RegisterRequest):
    """
    Registers a new customer account.
    """
    try:
        customer = customer_service.register_customer(
            name=request.name,
            email=request.email,
            password=request.password,
        )
    except CustomerAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A customer with this email already exists.",
        ) from None

    return customer


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login_customer(request: LoginRequest):
    """
    Authenticates a customer and returns a JWT access token.
    """
    try:
        result = customer_service.authenticate_customer(
            email=request.email,
            password=request.password,
        )
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )  from None

    return result
