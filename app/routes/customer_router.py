from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_users_path
from app.repositories.user_repository import UserRepository
from app.routes.auth_router import get_active_customer
from app.schemas.users import UserReading, UserUpdating

router = APIRouter(tags=["Customer"])


def _user_repository() -> UserRepository:
    return UserRepository(get_users_path())


def _saved_reading(user) -> UserReading:
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid user credentials")
    return user.to_reading()


@router.get(
    "/customers/me",
    response_model=UserReading,
    summary="Get your customer profile",
    description="Returns the signed-in customer's profile.",
    responses={401: {"description": "Sign-in required"}, 403: {"description": "Only customers can view a customer profile"}},
)
def get_customer(customer: UserReading = Depends(get_active_customer)) -> UserReading:
    return customer


@router.patch(
    "/customers/me",
    response_model=UserReading,
    summary="Update your customer profile",
    description="Updates the supplied profile fields of the signed-in customer. Omitted fields stay unchanged; email, role and account state cannot be changed.",
    responses={
        401: {"description": "Sign-in required"},
        403: {"description": "Only customers can update a customer profile"},
        422: {"description": "Invalid customer fields."},
    },
)
def update_customer(data: UserUpdating, customer: UserReading = Depends(get_active_customer)) -> UserReading:
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        return customer
    return _saved_reading(_user_repository().update_user(customer.email, changes))


@router.post(
    "/customers/me/deactivate",
    response_model=UserReading,
    summary="Deactivate your customer account",
    description="Permanently deactivates the signed-in customer's account. Its tokens stop working immediately.",
    responses={401: {"description": "Sign-in required"}, 403: {"description": "Only customers can deactivate a customer account"}},
)
def deactivate_customer(customer: UserReading = Depends(get_active_customer)) -> UserReading:
    return _saved_reading(_user_repository().deactivate_user(customer.email))
