# app/schemas/equipment_schema.py

from pydantic import BaseModel
from typing import Optional, Literal

# ✅ Allowed status values for equipment
EquipmentStatus = Literal["available", "assigned", "maintenance", "retired", "damaged"]



# Create new equipment

class EquipmentCreate(BaseModel):
    name: str
    category: str
    brand: str
    model: str
    serial_number: str
    assigned_to: Optional[str] = None
    status: EquipmentStatus = "available"



# Update equipment info

class EquipmentUpdate(BaseModel):
    assigned_to: Optional[str] = None
    status: Optional[EquipmentStatus] = None



# Update only status

class EquipmentStatusUpdate(BaseModel):
    status: EquipmentStatus



# Response model

class EquipmentResponse(EquipmentCreate):
    id: str



# Assign equipment to a user

#from pydantic import BaseModel

class EquipmentAssignUpdate(BaseModel):
    assigned_to: str
    status: str