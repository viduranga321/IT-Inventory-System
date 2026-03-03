from fastapi import APIRouter, Depends
from app.utils.roles import require_roles

router = APIRouter(
    prefix="/test",
    tags=["Test Routes"]
)

@router.get("/admin-only")
async def admin_route(current_user: dict = Depends(require_roles("admin"))):
    return {"message": f"Hello Admin {current_user['name']}"}

@router.get("/manager-admin")
async def manager_admin_route(current_user: dict = Depends(require_roles("admin", "manager"))):
    return {"message": f"Hello {current_user['role']} {current_user['name']}"}