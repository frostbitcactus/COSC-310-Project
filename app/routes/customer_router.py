from fastapi import APIRouter, HTTPException, Path, Header, Depends, Body
from app.schemas.customer import CustomerReading, CustomerUpdating
from app.repositories.customer_repository import CustomerRepository
from app.services.customer_service import CustomerService, CustomerNotFound, CustomerInvalidFields
from app.core.config import get_customers_paths

router = APIRouter(tags=["Customer"])

def _customer_service() -> CustomerService:
    return CustomerService(CustomerRepository(get_customers_paths()))

def _verify_current_customer_user_email(email : str, current_user_email : str) -> None:
    if current_user_email.lower() != email.lower():
        raise HTTPException(status_code=403, detail="Forbidden: You can only access your own account.")

def _verify_current_customer_is_active(email : str) -> None:
    try:
        customer : CustomerReading | None= _customer_service().get_customer(email)

        if customer is not None and not customer.active:
            raise HTTPException(status_code=401, detail="Account is inactive.")

    except CustomerNotFound:
        raise HTTPException(status_code=401,detail="Invalid user credentials.")

"""Temporary authorization and authentication waiting for P1's official authentication implementation
    Delete VALID_CUSTOMER_EMAILS """

VALID_CUSTOMER_EMAILS : set[str] = {
    "liam.vance.kelowna@gmail.com",
    "chloe.macleod.yyc@gmail.com",
    "marcus.chen.vic@gmail.com"
}

"""Temporary authorization and authentication waiting for P1's official authentication implementation
    Change function definition of get_current_user_email once P1 implemented their part"""

def get_current_user_email(current_user_email : str | None = Header(
    default=None,
    alias = "Current-User-Email",
    description= "Temporary logged-in customer email for testing"      
)) -> str:

    if not current_user_email:
        raise HTTPException(status_code=401, detail= "Authentication credentials were not provided.")

    if current_user_email.lower() not in VALID_CUSTOMER_EMAILS:
        raise HTTPException(status_code=401, detail= "Invalid user credentials")

    _verify_current_customer_is_active(current_user_email)
    
    return current_user_email.lower()
    

@router.get(
    "/customers/{email}",
    response_model=CustomerReading,
    summary="Get customer data",
    description="Returns a singular customer profile by their email (customer_id)",
    responses = {
        404 : {
            "description" : "No customer exists with this email address.",
            "content": {"application/json": {"example": {"detail": "Customer not found"}}},
        }
    }
)
def get_customer(email : str = Path(description="Email address of the customer"), current_user_email: str = Depends(get_current_user_email)) -> CustomerReading | None:
    _verify_current_customer_user_email(email, current_user_email)

    try:
        return _customer_service().get_customer(email)
    except CustomerNotFound:
        raise HTTPException(status_code=404, detail="Customer Not Found")

@router.patch(
    "/customers/{email}",
    response_model=CustomerReading,
    summary="Update customer data",
    description="Updates Customer fields using allowed the CustomerUpdating schema",
    responses = {
        404 : {"description" : "No customer exists with this email address."},
        422 : {"description" : "Invalid customer fields."}
    }
)
def update_customer(email : str = Path(description="Email address of the customer"), current_user_email: str = Depends(get_current_user_email), data : CustomerUpdating  = Body(description="Data of customer to be used in updating")) -> CustomerReading | None:
    _verify_current_customer_user_email(email, current_user_email)
    
    try:
        return _customer_service().update_customer(email, data)
    except CustomerNotFound:
        raise HTTPException(status_code=404, detail="Customer Not Found")

    except CustomerInvalidFields:
        raise HTTPException(status_code=422, detail="Invalid customer fields inputted")

@router.post(
    "/customers/{email}/deactivate",
    response_model=CustomerReading,
    summary="Deactivate customer account",
    description="Permanent deactivation of customer account",
    responses = {
        404: {
                "description": "No customer exists with this email address.",
                "content": {"application/json": {"example": {"detail": "Customer not found"}}},
        }
    }
)
def deactivate_customer(email: str = Path(description="Email address of the customer"),  current_user_email: str = Depends(get_current_user_email)) -> CustomerReading | None:
    _verify_current_customer_user_email(email, current_user_email)

    try:
        return _customer_service().deactivate_customer(email)
    except CustomerNotFound:
        raise HTTPException(status_code=404, detail="Customer not found")
