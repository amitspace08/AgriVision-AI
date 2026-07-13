import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock
from bson import ObjectId
from datetime import datetime

# Import FastAPI app and database helper
from app.main import app
from app.database import get_database

client = TestClient(app)

# 1. Test Server Root API
def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "AgriVision AI"
    assert data["status"] == "Healthy"
    assert "docs_url" in data

# 2. Test Auth Endpoints (Using Mock Database Queries)
@patch("app.routes.auth.get_database")
def test_register_user_success(mock_get_db):
    # Setup mock collections
    mock_db = MagicMock()
    mock_get_db.return_value = mock_db
    
    # Mock find_one to return None (no existing email)
    mock_db.users.find_one = AsyncMock(return_value=None)
    
    # Mock insert_one to simulate database save
    mock_inserted_id = ObjectId()
    mock_db.users.insert_one = AsyncMock(return_value=MagicMock(inserted_id=mock_inserted_id))
    
    # Mock find_one (after insert) to return the saved user structure
    mock_saved_user = {
        "_id": str(mock_inserted_id),
        "name": "Arjun Singh",
        "email": "arjun@gmail.com",
        "location": {"state": "Punjab", "district": "Ludhiana", "market": "Khanna Mandi"},
        "preferred_crop": "Corn",
        "created_at": datetime.utcnow().isoformat()
    }
    mock_db.users.find_one = AsyncMock(side_effect=[None, mock_saved_user])

    # Send register payload
    payload = {
        "name": "Arjun Singh",
        "email": "arjun@gmail.com",
        "password": "securepassword123",
        "location": {"state": "Punjab", "district": "Ludhiana", "market": "Khanna Mandi"},
        "preferred_crop": "Corn"
    }
    
    response = client.post("/api/auth/register", json=payload)
    
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["name"] == "Arjun Singh"
    assert res_data["email"] == "arjun@gmail.com"
    assert "password" not in res_data

@patch("app.routes.auth.get_database")
def test_register_user_duplicate_email(mock_get_db):
    mock_db = MagicMock()
    mock_get_db.return_value = mock_db
    
    # Mock find_one to return an existing user dict
    mock_db.users.find_one = AsyncMock(return_value={"email": "arjun@gmail.com"})
    
    payload = {
        "name": "Arjun Singh",
        "email": "arjun@gmail.com",
        "password": "securepassword123"
    }
    
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

# 3. Test Market Intelligence Endpoints
@patch("app.services.market_service.get_states_list")
def test_get_states(mock_get_states):
    # Mock return list
    mock_get_states.return_value = ["Maharashtra", "Punjab", "Uttar Pradesh"]
    
    response = client.get("/api/market/states")
    assert response.status_code == 200
    assert response.json() == ["Maharashtra", "Punjab", "Uttar Pradesh"]

@patch("app.services.market_service.generate_market_recommendation")
def test_get_market_recommendation(mock_gen_rec):
    # Mock response schema
    from app.models.market import AIPriceRecommendation
    mock_rec = AIPriceRecommendation(
        recommendation="SELL NOW",
        explanation="Current prices are 8.2% above average. Trend is downward.",
        current_price=2450.0,
        average_30day=2264.3,
        price_difference_pct=8.2,
        trend="DOWNWARD",
        suggested_action_days=0
    )
    mock_gen_rec.return_value = mock_rec
    
    response = client.get("/api/market/recommend?state=Maharashtra&district=Pune&market=Pune+(APMC)&commodity=Tomato")
    assert response.status_code == 200
    data = response.json()
    assert data["recommendation"] == "SELL NOW"
    assert data["current_price"] == 2450.0
    assert data["price_difference_pct"] == 8.2
