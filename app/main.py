from fastapi import Depends, FastAPI
from app.database import database
from app.routes import auth_routes
from app.utils.dependencies import get_current_user
from app.routes.test_routes import router as test_router
from app.routes.equipment_routes import router as equipment_router
from app.routes import auth_routes, test_routes

app = FastAPI(title="IT Equipment Inventory API")

app.include_router(auth_routes.router,prefix="/auth", tags=["Authentication"])
app.include_router(test_router)
app.include_router(equipment_router)
app.include_router(auth_routes.router)
app.include_router(test_routes.router)

@app.get("/")
async def root():
    return {"message": "IT Inventory System API Running"}

@app.get("/protected")
async def protected_route(current_user: dict = Depends(get_current_user)):
    return {
        "message": "You accessed protected route",
        "user": {
            "email": current_user["email"],
            "role": current_user["role"]
        }
    }