from fastapi import APIRouter, Query, HTTPException, status
from typing import List
from app.models.market import MarketPriceRecord, AIPriceRecommendation
from app.services import market_service

router = APIRouter(prefix="/market", tags=["Market Intelligence"])

@router.get("/states", response_model=List[str])
async def get_states():
    try:
        return await market_service.get_states_list()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/districts", response_model=List[str])
async def get_districts(state: str = Query(..., description="Filter districts by state name")):
    try:
        return await market_service.get_districts_list(state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/markets", response_model=List[str])
async def get_markets(
    state: str = Query(...), 
    district: str = Query(...)
):
    try:
        return await market_service.get_markets_list(state, district)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/commodities", response_model=List[str])
async def get_commodities():
    try:
        return await market_service.get_commodities_list()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trends")
async def get_trends(
    state: str = Query(...),
    district: str = Query(...),
    market: str = Query(...),
    commodity: str = Query(...),
    days: int = Query(30, description="Retrieve history for 7, 30 or 90 days")
):
    if days not in [7, 30, 90]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Days filter must be 7, 30, or 90"
        )
    try:
        return await market_service.get_historical_prices(state, district, market, commodity, days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommend", response_model=AIPriceRecommendation)
async def get_recommendation(
    state: str = Query(...),
    district: str = Query(...),
    market: str = Query(...),
    commodity: str = Query(...)
):
    try:
        return await market_service.generate_market_recommendation(state, district, market, commodity)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(val_err))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
