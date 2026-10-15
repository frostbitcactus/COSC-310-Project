from fastapi import FastAPI
from app.routes import menu_item_router, menu_item_write_router, restaurant_router
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.include_router(restaurant_router.router)
app.include_router(menu_item_router.router)
app.include_router(menu_item_write_router.router)


@app.get("/health")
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
