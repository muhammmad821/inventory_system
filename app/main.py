from fastapi import FastAPI

from app.routes.auth import router as auth_router

app = FastAPI(
    title="Inventory Management System"
)

# Register Auth Routes
app.include_router(auth_router)


@app.get("/")
def home():

    return {
        "message": "Inventory System API Running"
    }