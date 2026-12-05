from app.core.exception_handlers import register_exception_handlers
from app.routes.cart_router import router as cart_router
from fastapi import FastAPI
from app.routes import auth_router, customer_router, menu_item_router, restaurant_router, delivery_router, driver_router
from fastapi.staticfiles import StaticFiles

from app.routes import order_router, report_router

app = FastAPI()
register_exception_handlers(app)

app.include_router(order_router.router)
app.include_router(restaurant_router.router)
app.include_router(menu_item_router.router)
app.include_router(auth_router.router)
app.include_router(customer_router.router)
app.include_router(delivery_router.router)
app.include_router(driver_router.router)
app.include_router(report_router.router)


@app.get(
    "/health", response_model=dict[str, str], tags=["Health"],
    summary="Check application health",
    description="Return a status of ok when the application can answer requests.",
)
def health():
    return {"status": "ok"}

app.mount(
    "/app",
    StaticFiles(
        directory="frontend",
        html=True
    ),
    name="frontend"
)

app.include_router(cart_router)
