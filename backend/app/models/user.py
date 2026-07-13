from pydantic import BaseModel, EmailStr, Field, BeforeValidator
from typing import Optional, Annotated
from datetime import datetime

# Custom type for handling MongoDB's ObjectId
PyObjectId = Annotated[str, BeforeValidator(str)]

class UserLocation(BaseModel):
    state: Optional[str] = None
    district: Optional[str] = None
    market: Optional[str] = None

class UserBase(BaseModel):
    name: str
    email: EmailStr
    location: Optional[UserLocation] = Field(default_factory=UserLocation)
    preferred_crop: Optional[str] = None

class UserRegister(UserBase):
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[UserLocation] = None
    preferred_crop: Optional[str] = None

class UserInDB(UserBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    password_hash: str
    reset_token: Optional[str] = None
    reset_token_expires: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class UserResponse(UserBase):
    id: PyObjectId = Field(alias="_id")
    created_at: datetime

    class Config:
        populate_by_name = True
