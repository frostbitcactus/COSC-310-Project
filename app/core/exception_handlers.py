from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.auth_service import AccountInactive, AuthenticationFailed, EmailAlreadyRegistered


async def authentication_failed(request: Request, error: AuthenticationFailed):
    return JSONResponse({"detail": str(error)}, status_code=401, headers={"WWW-Authenticate": "Bearer"})


async def account_inactive(request: Request, error: AccountInactive):
    return JSONResponse({"detail": str(error)}, status_code=403)


async def email_already_registered(request: Request, error: EmailAlreadyRegistered):
    return JSONResponse({"detail": str(error)}, status_code=409)


def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(AuthenticationFailed, authentication_failed)
    app.add_exception_handler(AccountInactive, account_inactive)
    app.add_exception_handler(EmailAlreadyRegistered, email_already_registered)
