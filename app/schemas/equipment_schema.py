from pydantic import BaseModel
from typing import Optional

class EquipmentCreate(BaseModel):
    name: str
    category: str  # e.g., Laptop, Monitor, Printer
    brand: str
    model: str
    serial_number: str
    assigned_to: Optional[str] = None  # user id or name
    status: str = "available"  # available, assigned, broken

class EquipmentUpdate(BaseModel):
    assigned_to: Optional[str] = None
    status: Optional[str] = None

class EquipmentResponse(EquipmentCreate):
    id: str  # MongoDB ObjectId as string