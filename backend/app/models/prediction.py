from pydantic import BaseModel, Field, BeforeValidator
from typing import Optional, Annotated
from datetime import datetime

# Custom type for handling MongoDB's ObjectId
PyObjectId = Annotated[str, BeforeValidator(str)]

class PredictionBase(BaseModel):
    crop_type: str
    disease_name: str
    confidence: float
    status: str  # "Healthy" or "Diseased"
    image_url: str

class PredictionCreate(PredictionBase):
    pass

class PredictionInDB(PredictionBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_id: PyObjectId
    created_at: datetime = Field(default_factory=datetime.utcnow)

class PredictionResponse(PredictionBase):
    id: PyObjectId = Field(alias="_id")
    user_id: PyObjectId
    created_at: datetime

    class Config:
        populate_by_name = True
