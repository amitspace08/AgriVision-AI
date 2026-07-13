from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from datetime import datetime, timedelta
import random
import logging
from pydantic import BaseModel, EmailStr
from app.database import get_database
from app.models.user import UserRegister, UserLogin, UserResponse, UserProfileUpdate, UserInDB
from app.utils.security import hash_password, verify_password, create_access_token, get_current_user_id

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    db = get_database()
    
    # Check if email is already registered
    existing_user = await db.users.find_one({"email": user_data.email.lower()})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
        
    # Prepare user data
    hashed_pwd = hash_password(user_data.password)
    user_dict = user_data.model_dump()
    user_dict.pop("password")
    user_dict["email"] = user_data.email.lower()
    
    user_in_db = UserInDB(
        **user_dict,
        password_hash=hashed_pwd,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    # Insert to DB
    insert_dict = user_in_db.model_dump(by_alias=True)
    if "id" in insert_dict and insert_dict["id"] is None:
        insert_dict.pop("_id", None) # Let MongoDB generate the _id
        
    result = await db.users.insert_one(insert_dict)
    
    # Fetch created user
    created_user = await db.users.find_one({"_id": result.inserted_id})
    return created_user

@router.post("/login")
async def login(credentials: UserLogin):
    db = get_database()
    
    # Find user
    user = await db.users.find_one({"email": credentials.email.lower()})
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
        
    # Generate token
    token = create_access_token(subject=str(user["_id"]))
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "location": user.get("location", {"state": "", "district": "", "market": ""}),
            "preferred_crop": user.get("preferred_crop", "")
        }
    }

@router.get("/profile", response_model=UserResponse)
async def get_profile(user_id: str = Depends(get_current_user_id)):
    db = get_database()
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/profile", response_model=UserResponse)
async def update_profile(profile_data: UserProfileUpdate, user_id: str = Depends(get_current_user_id)):
    db = get_database()
    
    update_dict = {}
    data = profile_data.model_dump(exclude_unset=True)
    
    if "name" in data:
        update_dict["name"] = data["name"]
    if "preferred_crop" in data:
        update_dict["preferred_crop"] = data["preferred_crop"]
    if "location" in data:
        location_data = data["location"]
        # Update specific nested fields
        for field in ["state", "district", "market"]:
            if field in location_data:
                update_dict[f"location.{field}"] = location_data[field]
                
    if not update_dict:
        raise HTTPException(status_code=400, detail="No update parameters provided")
        
    update_dict["updated_at"] = datetime.utcnow()
    
    # Run update
    await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_dict}
    )
    
    # Return updated profile
    updated_user = await db.users.find_one({"_id": ObjectId(user_id)})
    return updated_user

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    token: str
    new_password: str

@router.post("/forgot-password")
async def forgot_password(request_data: ForgotPasswordRequest):
    db = get_database()
    user = await db.users.find_one({"email": request_data.email.lower()})
    
    # Simulated code
    reset_code = f"{random.randint(100000, 999999)}"
    expiry = datetime.utcnow() + timedelta(minutes=15)
    
    if not user:
        return {
            "message": "If the email is registered, a password recovery code has been simulated.",
            "status": "simulated"
        }
        
    # Save code to DB
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {
            "reset_token": reset_code,
            "reset_token_expires": expiry,
            "updated_at": datetime.utcnow()
        }}
    )
    
    logging.getLogger(__name__).info(f"Password reset requested for {request_data.email}. Code is {reset_code}")
    
    return {
        "message": "If the email is registered, a password recovery code has been simulated.",
        "status": "success",
        "reset_token": reset_code  # Exposing it in response makes local dev testing extremely simple
    }

@router.post("/reset-password")
async def reset_password(request_data: ResetPasswordRequest):
    db = get_database()
    
    if len(request_data.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")
        
    user = await db.users.find_one({"email": request_data.email.lower()})
    
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or recovery code")
        
    # Check token matching & expiration
    saved_token = user.get("reset_token")
    token_expiry = user.get("reset_token_expires")
    
    if not saved_token or saved_token != request_data.token:
        raise HTTPException(status_code=400, detail="Invalid email or recovery code")
        
    if token_expiry and token_expiry < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Recovery code has expired")
        
    # Hash new password
    hashed_pwd = hash_password(request_data.new_password)
    
    # Save to database
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {
            "password_hash": hashed_pwd,
            "reset_token": None,
            "reset_token_expires": None,
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {"message": "Password reset successfully"}

