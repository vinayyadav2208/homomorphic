from fastapi import APIRouter, HTTPException, Depends
from backend.models.user import UserCreate, UserLogin, UserResponse, UserInDB
from backend.database.mongodb_config.db import users_collection
import hashlib
from datetime import datetime
import uuid

router = APIRouter(prefix="/auth", tags=["auth"])

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate):
    existing_user = await users_collection.find_one({"username": user.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    user_dict = user.dict()
    hashed_pwd = hash_password(user_dict.pop("password"))
    
    new_user = UserInDB(
        _id=str(uuid.uuid4()),
        **user_dict,
        hashed_password=hashed_pwd,
        created_at=datetime.utcnow()
    )
    
    await users_collection.insert_one(new_user.dict(by_alias=True))
    
    return new_user

@router.post("/login", response_model=UserResponse)
async def login(credentials: UserLogin):
    user = await users_collection.find_one({"username": credentials.username})
    if not user:
        raise HTTPException(status_code=400, detail="Invalid username or password")
    
    hashed_pwd = hash_password(credentials.password)
    if hashed_pwd != user["hashed_password"]:
        raise HTTPException(status_code=400, detail="Invalid username or password")
    
    return UserInDB(**user)
