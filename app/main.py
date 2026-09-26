from fastapi import FastAPI
from app.routes import restaurant_router

app = FastAPI()

app.include_router(restaurant_router.router)

@app.get("/health")
def health():
    return {"status": "ok"}
