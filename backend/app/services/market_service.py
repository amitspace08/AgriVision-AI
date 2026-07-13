from datetime import datetime, timedelta
from typing import List, Dict, Any
from app.database import get_database
from app.models.market import AIPriceRecommendation

async def get_states_list() -> List[str]:
    """Retrieve distinct states from market history."""
    db = get_database()
    states = await db.market_history.distinct("state")
    return sorted(states)

async def get_districts_list(state: str) -> List[str]:
    """Retrieve distinct districts in a state."""
    db = get_database()
    districts = await db.market_history.distinct("district", {"state": state})
    return sorted(districts)

async def get_markets_list(state: str, district: str) -> List[str]:
    """Retrieve distinct markets in a state & district."""
    db = get_database()
    markets = await db.market_history.distinct("market", {"state": state, "district": district})
    return sorted(markets)

async def get_commodities_list() -> List[str]:
    """Retrieve distinct commodities available in market history."""
    db = get_database()
    commodities = await db.market_history.distinct("commodity")
    return sorted(commodities)

async def get_historical_prices(state: str, district: str, market: str, commodity: str, days: int) -> List[Dict[str, Any]]:
    """Fetch historical price rates for charts."""
    db = get_database()
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    cursor = db.market_history.find({
        "state": state,
        "district": district,
        "market": market,
        "commodity": commodity,
        "date": {"$gte": cutoff_date}
    }).sort("date", 1)
    
    records = await cursor.to_list(length=200)
    return [
        {
            "date": rec["date"].strftime("%Y-%m-%d"),
            "min_price": rec["min_price"],
            "max_price": rec["max_price"],
            "modal_price": rec["modal_price"]
        }
        for rec in records
    ]

async def generate_market_recommendation(
    state: str, district: str, market: str, commodity: str
) -> AIPriceRecommendation:
    """Run Recommendation Engine calculations and output decision + explanation."""
    db = get_database()
    
    # 1. Fetch past 30 days of price data
    cutoff_30d = datetime.utcnow() - timedelta(days=30)
    cursor = db.market_history.find({
        "state": state,
        "district": district,
        "market": market,
        "commodity": commodity,
        "date": {"$gte": cutoff_30d}
    }).sort("date", -1) # Latest price first
    
    records = await cursor.to_list(length=40)
    if not records:
        raise ValueError(f"No price data found for {commodity} in {market}")
        
    # Latest transacted price
    latest_rec = records[0]
    current_price = latest_rec["modal_price"]
    
    # 30-day average
    prices_30d = [r["modal_price"] for r in records]
    avg_30d = sum(prices_30d) / len(prices_30d)
    
    # Calculate variance
    price_diff_pct = ((current_price - avg_30d) / avg_30d) * 100
    
    # Assess trend slope (comparing last 5 days to previous period)
    trend = "STABLE"
    suggested_days = 0
    if len(records) >= 10:
        recent_avg = sum(prices_30d[:5]) / 5
        older_avg = sum(prices_30d[5:10]) / 5
        slope = ((recent_avg - older_avg) / older_avg) * 100
        if slope > 1.5:
            trend = "UPWARD"
        elif slope < -1.5:
            trend = "DOWNWARD"
            
    # Decision Engine Logic
    if price_diff_pct >= 6.0:
        if trend == "UPWARD":
            recommendation = "HOLD / WAIT"
            explanation = (
                f"Current Mandi price of ₹{current_price}/quintal is {price_diff_pct:.1f}% above the 30-day average "
                f"(₹{avg_30d:.2f}) and market trend is UPWARD. Demand is surging. "
                f"Wait a few days to maximize your profits."
            )
            suggested_days = 4
        else:
            recommendation = "SELL NOW"
            explanation = (
                f"Mandi price of ₹{current_price}/quintal has peaked at {price_diff_pct:.1f}% above the 30-day average "
                f"of ₹{avg_30d:.2f}. The trend is {trend.lower()}, indicating price stabilizer stages. "
                f"We recommend selling now to secure peak margins."
            )
            suggested_days = 0
            
    elif price_diff_pct <= -5.0:
        if trend == "UPWARD":
            recommendation = "HOLD / WAIT"
            explanation = (
                f"Although current price (₹{current_price}/quintal) is below average by {abs(price_diff_pct):.1f}%, "
                f"the 5-day market trend is UPWARD, signaling price recovery. "
                f"Hold your stock for 5-7 days for better returns."
            )
            suggested_days = 6
        else:
            recommendation = "HOLD / WAIT"
            explanation = (
                f"Current price is {abs(price_diff_pct):.1f}% below average and the trend is downward. "
                f"This dip is likely seasonal. Avoid panic selling. Hold stock for price correction."
            )
            suggested_days = 10
            
    else: # Stable region (-5% to +6%)
        if trend == "UPWARD":
            recommendation = "HOLD / WAIT"
            explanation = (
                f"Prices are healthy (₹{current_price}/quintal) and climbing steadily (+{price_diff_pct:.1f}% vs average). "
                f"Hold stock for a brief window as price is expected to rise further."
            )
            suggested_days = 3
        elif trend == "DOWNWARD":
            recommendation = "SELL NOW"
            explanation = (
                f"Mandi prices are within normal ranges (₹{current_price}/quintal) but showing a downward slide. "
                f"Sell immediately before the price falls further below the 30-day average."
            )
            suggested_days = 0
        else:
            recommendation = "SELL NOW"
            explanation = (
                f"Prices are stable at ₹{current_price}/quintal (just {price_diff_pct:+.1f}% of average). "
                f"No major supply shifts expected. Recommend selling to clear inventory."
            )
            suggested_days = 0

    return AIPriceRecommendation(
        recommendation=recommendation,
        explanation=explanation,
        current_price=round(current_price, 2),
        average_30day=round(avg_30d, 2),
        price_difference_pct=round(price_diff_pct, 2),
        trend=trend,
        suggested_action_days=suggested_days
    )
