from pydantic import BaseModel, Field, BeforeValidator
from typing import Optional, Annotated, List
from datetime import datetime

# Custom type for handling MongoDB's ObjectId
PyObjectId = Annotated[str, BeforeValidator(str)]

class MarketPriceRecord(BaseModel):
    state: str
    district: str
    market: str
    commodity: str
    min_price: float
    max_price: float
    modal_price: float
    date: datetime

class MarketPriceRecordInDB(MarketPriceRecord):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)

    class Config:
        populate_by_name = True

class MarketQuery(BaseModel):
    state: str
    district: str
    market: str
    commodity: str

class AIPriceRecommendation(BaseModel):
    recommendation: str  # "SELL NOW", "HOLD / WAIT", "ACCUMULATE / HOLD"
    explanation: str
    current_price: float
    average_30day: float
    price_difference_pct: float
    trend: str  # "UPWARD", "DOWNWARD", "STABLE"
    suggested_action_days: Optional[int] = None
