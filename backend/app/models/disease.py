from pydantic import BaseModel, Field, BeforeValidator
from typing import List, Optional, Annotated

# Custom type for handling MongoDB's ObjectId
PyObjectId = Annotated[str, BeforeValidator(str)]

class TreatmentItem(BaseModel):
    name: str
    instructions: str

class DiseaseBase(BaseModel):
    disease_id: str  # Unique slug, e.g. "tomato_early_blight"
    disease_name: str
    crop: str
    scientific_description: str
    symptoms: List[str]
    causes: List[str]
    severity: str  # "Low", "Medium", "High"
    chemical_treatment: List[TreatmentItem]
    organic_treatment: List[TreatmentItem]
    preventive_measures: List[str]
    expected_recovery_time: str
    safety_instructions: List[str]

class DiseaseInDB(DiseaseBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)

class DiseaseResponse(DiseaseBase):
    id: PyObjectId = Field(alias="_id")

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "disease_id": "tomato_early_blight",
                "disease_name": "Tomato Early Blight",
                "crop": "Tomato",
                "scientific_description": "A fungal disease caused by Alternaria solani...",
                "symptoms": ["Dark brown spots with concentric rings on older leaves"],
                "causes": ["High humidity", "Warm temperatures"],
                "severity": "Medium",
                "chemical_treatment": [{"name": "Fungicide", "instructions": "Apply chlorothalonil weekly..."}],
                "organic_treatment": [{"name": "Neem Oil", "instructions": "Spray organic neem oil extract..."}],
                "preventive_measures": ["Rotate crops", "Prune lower branches"],
                "expected_recovery_time": "10-14 days",
                "safety_instructions": ["Wear protective gloves", "Wash hands after application"]
            }
        }
