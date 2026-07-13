from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status, Query
from bson import ObjectId
from datetime import datetime
from typing import List, Optional
from app.database import get_database
from app.models.prediction import PredictionResponse, PredictionInDB
from app.services import ml_service, cloudinary
from app.utils.security import get_current_user_id

router = APIRouter(prefix="/predict", tags=["Disease Prediction & History"])

@router.post("/scan")
async def scan_leaf(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    db = get_database()
    
    # 1. Read file bytes
    try:
        contents = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not read upload file: {e}"
        )
        
    # 2. Upload image to Storage (Cloudinary or local)
    image_url = await cloudinary.upload_image(contents, file.filename)
    
    # 3. Perform ML Classification
    raw_class, confidence = ml_service.predict(contents, file.filename)
    details = ml_service.format_prediction(raw_class)
    
    # 4. Lookup symptoms, treatments from static metadata collection
    disease_metadata = await db.diseases_treatments.find_one({"disease_id": details["disease_id"]})
    
    # Fallback to standard healthy/unmapped object if DB is not seeded or matching
    if not disease_metadata:
        disease_metadata = {
            "disease_id": details["disease_id"],
            "disease_name": details["disease"],
            "crop": details["crop"],
            "scientific_description": f"Detailed diagnostic records for {details['disease']} are being compiled.",
            "symptoms": ["Consult local agricultural officer for visual confirmation."],
            "causes": ["Awaiting micro-climate data correlation."],
            "severity": "Low" if details["status"] == "Healthy" else "Medium",
            "chemical_treatment": [],
            "organic_treatment": [],
            "preventive_measures": ["Practice field sanitation and crop rotation."],
            "expected_recovery_time": "N/A",
            "safety_instructions": []
        }
        
    # 5. Insert scan into User Predictions Collection
    new_prediction = PredictionInDB(
        crop_type=details["crop"],
        disease_name=details["disease"],
        confidence=confidence,
        status=details["status"],
        image_url=image_url,
        user_id=user_id,
        created_at=datetime.utcnow()
    )
    
    insert_dict = new_prediction.model_dump(by_alias=True)
    if "id" in insert_dict and insert_dict["id"] is None:
        insert_dict.pop("_id", None)
        
    result = await db.predictions.insert_one(insert_dict)
    
    # Return structured diagnostic result
    return {
        "prediction_id": str(result.inserted_id),
        "crop_type": details["crop"],
        "disease_name": details["disease"],
        "confidence": round(confidence, 4),
        "status": details["status"],
        "image_url": image_url,
        "created_at": new_prediction.created_at,
        "metadata": {
            "scientific_description": disease_metadata.get("scientific_description"),
            "symptoms": disease_metadata.get("symptoms", []),
            "causes": disease_metadata.get("causes", []),
            "severity": disease_metadata.get("severity", "Medium"),
            "chemical_treatment": disease_metadata.get("chemical_treatment", []),
            "organic_treatment": disease_metadata.get("organic_treatment", []),
            "preventive_measures": disease_metadata.get("preventive_measures", []),
            "expected_recovery_time": disease_metadata.get("expected_recovery_time", ""),
            "safety_instructions": disease_metadata.get("safety_instructions", [])
        }
    }

@router.get("/history", response_model=List[PredictionResponse])
async def get_history(
    user_id: str = Depends(get_current_user_id),
    search: Optional[str] = Query(None, description="Search by crop or disease"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (Healthy/Diseased)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    db = get_database()
    query = {"user_id": user_id}
    
    # Implement status filter
    if status_filter:
        query["status"] = status_filter
        
    # Implement text search across Crop or Disease Name
    if search:
        query["$or"] = [
            {"crop_type": {"$regex": search, "$options": "i"}},
            {"disease_name": {"$regex": search, "$options": "i"}}
        ]
        
    cursor = db.predictions.find(query).sort("created_at", -1).skip(skip).limit(limit)
    history_items = await cursor.to_list(length=limit)
    return history_items

@router.delete("/history/{prediction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_history_item(
    prediction_id: str,
    user_id: str = Depends(get_current_user_id)
):
    db = get_database()
    
    if not ObjectId.is_valid(prediction_id):
        raise HTTPException(status_code=400, detail="Invalid prediction ID")
        
    # Check ownership
    item = await db.predictions.find_one({"_id": ObjectId(prediction_id)})
    if not item:
        raise HTTPException(status_code=404, detail="Prediction record not found")
        
    if item["user_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this prediction"
        )
        
    # Delete from DB
    await db.predictions.delete_one({"_id": ObjectId(prediction_id)})
    return None

@router.get("/history/{prediction_id}/report")
async def get_report(
    prediction_id: str,
    user_id: str = Depends(get_current_user_id)
):
    db = get_database()
    
    if not ObjectId.is_valid(prediction_id):
        raise HTTPException(status_code=400, detail="Invalid prediction ID")
        
    item = await db.predictions.find_one({"_id": ObjectId(prediction_id), "user_id": user_id})
    if not item:
        raise HTTPException(status_code=404, detail="Prediction record not found")
        
    # Lookup detailed metadata
    disease_id = f"{item['crop_type'].lower()}_{item['disease_name'].lower()}".replace(" ", "_").replace(",", "")
    disease_metadata = await db.diseases_treatments.find_one({"disease_id": disease_id})
    
    # Structure a nice formal report
    return {
        "report_title": f"AgriVision AI - Crop Health Diagnostic Report",
        "generated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "prediction_id": str(item["_id"]),
        "crop": item["crop_type"],
        "diagnosis": item["disease_name"],
        "status": item["status"],
        "confidence": f"{item['confidence'] * 100:.2f}%",
        "image_source": item["image_url"],
        "diagnostic_details": {
            "description": disease_metadata.get("scientific_description") if disease_metadata else "N/A",
            "symptoms": disease_metadata.get("symptoms", []) if disease_metadata else [],
            "causes": disease_metadata.get("causes", []) if disease_metadata else [],
            "severity": disease_metadata.get("severity", "Medium") if disease_metadata else "Medium",
            "recovery_window": disease_metadata.get("expected_recovery_time", "N/A") if disease_metadata else "N/A"
        },
        "recommended_treatment": {
            "organic": disease_metadata.get("organic_treatment", []) if disease_metadata else [],
            "chemical": disease_metadata.get("chemical_treatment", []) if disease_metadata else [],
            "preventive_actions": disease_metadata.get("preventive_measures", []) if disease_metadata else [],
            "safety_guidelines": disease_metadata.get("safety_instructions", []) if disease_metadata else []
        }
    }
