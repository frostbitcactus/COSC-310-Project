from typing import get_args

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_access_token_minutes, get_auth_secret_key, get_users_path
from app.repositories.user_repository import UserRepository
from app.schemas.users import LoginRequest, TokenResponse, UserReading, UserRegistration, UserRole
from app.services.auth_service import AccountInactive, AuthenticationFailed, AuthService, EmailAlreadyRegistered

router = APIRouter(prefix="/auth", tags=["Authentication"])

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Paste the access_token returned by POST /auth/login.",
)

UNAUTHORIZED_RESPONSE = {
    "description": "Missing, invalid or expired token, or the account no longer exists or is deactivated",
    "content": {"application/json": {"example": {"detail": "Not authenticated"}}},
}
FORBIDDEN_RESPONSE = {
    "description": "The signed-in user's role does not allow this action",
    "content": {"application/json": {"example": {"detail": "Only customers can perform this action"}}},
}


def get_auth_service() -> AuthService:
    return AuthService(UserRepository(get_users_path()), get_auth_secret_key(), get_access_token_minutes())


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=401, detail=detail, headers={"WWW-Authenticate": "Bearer"})


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    service: AuthService = Depends(get_auth_service),
) -> UserReading:
    if credentials is None:
        raise _unauthorized("Not authenticated")
    try:
        return service.get_current_user(credentials.credentials)
    except AuthenticationFailed as error:
        raise _unauthorized(str(error))


def require_roles(*roles: UserRole):
    if not roles or any(role not in get_args(UserRole) for role in roles):
        raise ValueError("At least one valid user role is required")

    def current_user_with_roles(user: UserReading = Depends(get_current_user)) -> UserReading:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Your role does not allow this action")
        return user

    return current_user_with_roles


def require_role(role: UserRole, label: str):
    def current_user_with_role(user: UserReading = Depends(get_current_user)) -> UserReading:
        if user.role != role:
            raise HTTPException(status_code=403, detail=f"Only {label} can perform this action")
        return user

    return current_user_with_role


get_active_customer = require_role("customer", "customers")
get_current_restaurant_manager = require_role("restaurant_manager", "restaurant managers")
get_current_admin = require_role("admin", "admins")


@router.post(
    "/register", response_model=UserReading, status_code=201,
    summary="Register a customer",
    description="Create an active customer account with a server-generated ID. The password is stored only as an "
                "Argon2 hash and is never returned. Clients cannot choose the ID, role or active state.",
    responses={
        409: {"description": "The email is already registered; no account is created",
              "content": {"application/json": {"example": {"detail": "Email is already registered"}}}},
        422: {"description": "Registration input does not satisfy the request schema"},
    },
)
def register(registration: UserRegistration, service: AuthService = Depends(get_auth_service)) -> UserReading:
    try:
        return service.register_customer(registration)
    except EmailAlreadyRegistered as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.post(
    "/login", response_model=TokenResponse,
    summary="Sign in",
    description="Check an email and password and return a bearer access token for protected requests. "
                "Send it as 'Authorization: Bearer <access_token>'. Signing out is done by discarding the token.",
    responses={
        401: {"description": "Incorrect email or password",
              "content": {"application/json": {"example": {"detail": "Incorrect email or password"}}}},
        403: {"description": "The password is correct but the account is deactivated",
              "content": {"application/json": {"example": {"detail": "Account is deactivated"}}}},
        422: {"description": "Login input does not satisfy the request schema"},
    },
)
def login(credentials: LoginRequest, service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    try:
        return service.login(credentials)
    except AuthenticationFailed as error:
        raise _unauthorized(str(error))
    except AccountInactive as error:
        raise HTTPException(status_code=403, detail=str(error))


@router.get(
    "/me", response_model=UserReading,
    summary="Get the signed-in user",
    description="Return the account that the bearer token belongs to, including its role. "
                "The account is reloaded on every request, so deactivated accounts are rejected.",
    responses={401: UNAUTHORIZED_RESPONSE},
)
def read_current_user(user: UserReading = Depends(get_current_user)) -> UserReading:
    return user
