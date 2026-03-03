from fastapi import APIRouter, HTTPException, Depends
from typing import List
from bson import ObjectId  # ✅ IMPORTANT

from app.schemas.equipment_schema import EquipmentCreate, EquipmentUpdate, EquipmentResponse
from app.utils.roles import require_roles
from app.database import equipment_collection

router = APIRouter(
    prefix="/equipment",
    tags=["Equipment"]
)

# ✅ CREATE
@router.post("/", response_model=EquipmentResponse)
async def create_equipment(
    equipment: EquipmentCreate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    result = await equipment_collection.insert_one(equipment.dict())
    equipment_data = await equipment_collection.find_one({"_id": result.inserted_id})
    equipment_data["id"] = str(equipment_data["_id"])
    return equipment_data


# ✅ LIST ALL
@router.get("/", response_model=List[EquipmentResponse])
async def list_equipment():
    equipments = []
    async for item in equipment_collection.find():
        item["id"] = str(item["_id"])
        equipments.append(item)
    return equipments


# ✅ GET BY ID
@router.get("/{equipment_id}", response_model=EquipmentResponse)
async def get_equipment(equipment_id: str):
    try:
        equipment = await equipment_collection.find_one(
            {"_id": ObjectId(equipment_id)}  # ✅ FIXED
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    equipment["id"] = str(equipment["_id"])
    return equipment


# ✅ UPDATE
@router.patch("/{equipment_id}", response_model=EquipmentResponse)
async def update_equipment(
    equipment_id: str,
    update: EquipmentUpdate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    try:
        result = await equipment_collection.update_one(
            {"_id": ObjectId(equipment_id)},  # ✅ FIXED
            {"$set": update.dict(exclude_none=True)}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Equipment not found or no changes")

    equipment = await equipment_collection.find_one(
        {"_id": ObjectId(equipment_id)}  # ✅ FIXED
    )

    equipment["id"] = str(equipment["_id"])
    return equipment