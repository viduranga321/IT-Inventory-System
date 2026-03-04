from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import jwt
from typing import Dict
from datetime import datetime, timedelta

SECRET_KEY = "my_super_secret_key_that_is_at_least_32_chars!"
ALGORITHM = "HS256"

# In-memory "database"
USERS_DB: Dict[str, Dict] = {}

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str

class UserLogin(BaseModel):
    email: str
    password: str

@router.post("/signup")
async def signup(user: UserCreate):
    if user.email in USERS_DB:
        raise HTTPException(status_code=400, detail="User already exists")
    USERS_DB[user.email] = user.dict()
    return {"message": "User created successfully"}

@router.post("/login")
async def login(user: UserLogin):
    stored_user = USERS_DB.get(user.email)
    if not stored_user or stored_user["password"] != user.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    payload = {
        "name": stored_user["name"],
        "email": stored_user["email"],
        "role": stored_user["role"],
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}