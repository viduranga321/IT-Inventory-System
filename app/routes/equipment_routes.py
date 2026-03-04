from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional
from bson import ObjectId  

from app.schemas.equipment_schema import (
    EquipmentCreate,
    EquipmentUpdate,
    EquipmentResponse,
    EquipmentAssignUpdate,
    EquipmentStatusUpdate
)
from app.utils.roles import require_roles
from app.database import equipment_collection

router = APIRouter(
    prefix="/equipment",
    tags=["Equipment"]
)


# CREATE EQUIPMENT

@router.post("/", response_model=EquipmentResponse)
async def create_equipment(
    equipment: EquipmentCreate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    existing = await equipment_collection.find_one({"serial_number": equipment.serial_number})
    if existing:
        raise HTTPException(status_code=400, detail="Equipment with this serial number already exists")

    result = await equipment_collection.insert_one(equipment.dict())
    equipment_data = await equipment_collection.find_one({"_id": result.inserted_id})
    equipment_data["id"] = str(equipment_data["_id"])
    return equipment_data


# LIST ALL EQUIPMENT

@router.get("/", response_model=List[EquipmentResponse])
async def list_equipment(
    category: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 10
):
    query = {}
    if category:
        query["category"] = category
    if status:
        query["status"] = status

    equipments = []
    async for item in equipment_collection.find(query).skip(skip).limit(limit):
        item["id"] = str(item["_id"])
        equipments.append(item)

    return equipments


# EQUIPMENT STATS

@router.get("/stats")
async def equipment_stats(
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    total = await equipment_collection.count_documents({})
    available = await equipment_collection.count_documents({"status": "available"})
    maintenance = await equipment_collection.count_documents({"status": "maintenance"})
    retired = await equipment_collection.count_documents({"status": "retired"})
    damaged = await equipment_collection.count_documents({"status": "damaged"})

    return {
        "total": total,
        "available": available,
        "maintenance": maintenance,
        "retired": retired,
        "damaged": damaged
    }


# GET EQUIPMENT BY ID

@router.get("/{equipment_id}", response_model=EquipmentResponse)
async def get_equipment(equipment_id: str):
    try:
        equipment = await equipment_collection.find_one({"_id": ObjectId(equipment_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    equipment["id"] = str(equipment["_id"])
    return equipment


# UPDATE EQUIPMENT

@router.patch("/{equipment_id}", response_model=EquipmentResponse)
async def update_equipment(
    equipment_id: str,
    update: EquipmentUpdate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    try:
        result = await equipment_collection.update_one(
            {"_id": ObjectId(equipment_id)},
            {"$set": update.dict(exclude_none=True)}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Equipment not found or no changes")

    equipment = await equipment_collection.find_one({"_id": ObjectId(equipment_id)})
    equipment["id"] = str(equipment["_id"])
    return equipment


# DELETE EQUIPMENT

@router.delete("/{equipment_id}", status_code=status.HTTP_200_OK)
async def delete_equipment(
    equipment_id: str,
    current_user: dict = Depends(require_roles("admin"))
):
    try:
        result = await equipment_collection.delete_one({"_id": ObjectId(equipment_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Equipment not found")

    return {"message": "Equipment deleted successfully"}


# UPDATE EQUIPMENT STATUS

@router.patch("/{equipment_id}/status", response_model=EquipmentResponse)
async def update_equipment_status(
    equipment_id: str,
    update: EquipmentStatusUpdate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    try:
        result = await equipment_collection.update_one(
            {"_id": ObjectId(equipment_id)},
            {"$set": {"status": update.status}}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Equipment not found")

    equipment = await equipment_collection.find_one({"_id": ObjectId(equipment_id)})
    equipment["id"] = str(equipment["_id"])
    return equipment


# ASSIGN EQUIPMENT TO USER

@router.patch("/{equipment_id}/assign", response_model=EquipmentResponse)
async def assign_equipment(
    equipment_id: str,
    update: EquipmentAssignUpdate,
    current_user: dict = Depends(require_roles("admin", "manager"))
):
    try:
        result = await equipment_collection.update_one(
            {"_id": ObjectId(equipment_id)},
            {"$set": {"assigned_to": update.assigned_to, "status": update.status}}
        )
    except:
        raise HTTPException(status_code=400, detail="Invalid equipment ID")

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Equipment not found")

    equipment = await equipment_collection.find_one({"_id": ObjectId(equipment_id)})
    equipment["id"] = str(equipment["_id"])
    return equipment