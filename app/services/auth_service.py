from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.repositories.user_repository import UserRepository
from app.schemas.users import LoginRequest, StoredUser, TokenResponse, UserReading

TOKEN_ALGORITHM = "HS256"
password_hasher = PasswordHash.recommended()


class AuthenticationFailed(Exception):
    pass


class AccountInactive(Exception):
    pass


class AuthService:
    def __init__(self, repository: UserRepository, secret_key: str, token_minutes: int):
        self.repository = repository
        self.secret_key = secret_key
        self.token_minutes = token_minutes

    def login(self, credentials: LoginRequest) -> TokenResponse:
        user = self.repository.get_by_email(credentials.email)
        if user is None or not password_hasher.verify(credentials.password, user.password_hash):
            raise AuthenticationFailed("Incorrect email or password")
        if not user.active:
            raise AccountInactive("Account is deactivated")

        return TokenResponse(
            access_token=self.create_access_token(user),
            expires_in=self.token_minutes * 60,
            user=user.to_reading(),
        )

    def create_access_token(self, user: StoredUser) -> str:
        issued_at = datetime.now(timezone.utc)
        claims = {
            "sub": user.email,
            "iat": issued_at,
            "exp": issued_at + timedelta(minutes=self.token_minutes),
        }
        return jwt.encode(claims, self.secret_key, algorithm=TOKEN_ALGORITHM)

    def get_current_user(self, token: str) -> UserReading:
        try:
            claims = jwt.decode(token, self.secret_key, algorithms=[TOKEN_ALGORITHM],
                                options={"require": ["sub", "exp"]})
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Invalid token")

        user = self.repository.get_by_email(claims["sub"])
        if user is None:
            raise AuthenticationFailed("User no longer exists")
        if not user.active:
            raise AuthenticationFailed("Account is deactivated")
        return user.to_reading()
