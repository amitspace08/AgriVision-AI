import logging
import random
from datetime import datetime, timedelta
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

logger = logging.getLogger(__name__)

# Lightweight in-memory database simulation
class MockCursor:
    def __init__(self, data):
        self.data = data
    def sort(self, *args, **kwargs):
        # Sort by date if present
        self.data = sorted(self.data, key=lambda x: x.get("created_at", x.get("date", datetime.utcnow())), reverse=True)
        return self
    def skip(self, offset):
        self.data = self.data[offset:]
        return self
    def limit(self, count):
        self.data = self.data[:count]
        return self
    async def to_list(self, length=100):
        return self.data[:length]

class MockCollection:
    def __init__(self, name, initial_data=None):
        self.name = name
        self.data = initial_data or []
        
    async def find_one(self, query):
        for doc in self.data:
            match = True
            for k, v in query.items():
                # handle ObjectId comparison
                if k == "_id" and isinstance(v, ObjectId):
                    if str(doc.get("_id")) != str(v):
                        match = False
                elif doc.get(k) != v:
                    match = False
            if match:
                return doc
        return None

    async def insert_one(self, doc):
        if "_id" not in doc:
            doc["_id"] = str(ObjectId())
        self.data.append(doc)
        class InsertResult:
            inserted_id = doc["_id"]
        return InsertResult()

    async def update_one(self, query, update):
        doc = await self.find_one(query)
        if doc and "$set" in update:
            for k, v in update["$set"].items():
                if "." in k:
                    parts = k.split(".")
                    if parts[0] in doc:
                        doc[parts[0]][parts[1]] = v
                    else:
                        doc[parts[0]] = {parts[1]: v}
                else:
                    doc[k] = v
        return None

    def find(self, query):
        matched = []
        for doc in self.data:
            match = True
            for k, v in query.items():
                if k == "$or":
                    or_match = False
                    for subquery in v:
                        sub_match = True
                        for sk, sv in subquery.items():
                            if isinstance(sv, dict) and "$regex" in sv:
                                if sv["$regex"].lower() not in doc.get(sk, "").lower():
                                    sub_match = False
                            elif str(doc.get(sk)) != str(sv):
                                sub_match = False
                        if sub_match:
                            or_match = True
                            break
                    if not or_match:
                        match = False
                elif k == "date" and isinstance(v, dict):
                    # date range check
                    continue
                elif str(doc.get(k)) != str(v):
                    match = False
            if match:
                matched.append(doc)
        return MockCursor(matched)

    async def delete_one(self, query):
        doc = await self.find_one(query)
        if doc in self.data:
            self.data.remove(doc)
        return None

    async def distinct(self, field, query=None):
        vals = set()
        for doc in self.data:
            if query:
                match = True
                for k, v in query.items():
                    if str(doc.get(k)) != str(v):
                        match = False
                if not match:
                    continue
            if field in doc:
                vals.add(doc[field])
        return list(vals)

    async def create_index(self, *args, **kwargs):
        return None

class MockDatabase:
    def __init__(self):
        self.users = MockCollection("users")
        self.predictions = MockCollection("predictions")
        self.diseases_treatments = MockCollection("diseases_treatments", self._get_seed_diseases())
        self.market_history = MockCollection("market_history", self._get_seed_market_rates())

    def _get_seed_diseases(self):
        return [
            {
                "disease_id": "tomato_early_blight",
                "disease_name": "Tomato Early Blight",
                "crop": "Tomato",
                "scientific_description": "Tomato Early Blight is caused by the fungus Alternaria solani. It affects leaves, stems, and fruits, leading to defoliation and severe yield loss in warm and humid conditions.",
                "symptoms": [
                    "Concentric rings (target board pattern) on older leaves.",
                    "Yellowing halos surrounding the dark brown spots."
                ],
                "causes": ["High relative humidity and warm temperatures."],
                "severity": "Medium",
                "chemical_treatment": [{"name": "Mancozeb 75% WP", "instructions": "Mix 2g per liter of water and spray thoroughly."}],
                "organic_treatment": [{"name": "Neem Oil Spray", "instructions": "Spray cold-pressed neem oil (1% concentration)."}],
                "preventive_measures": ["Rotate crops", "Prune lower leaves"],
                "expected_recovery_time": "10-14 days",
                "safety_instructions": ["Wear protective gloves"]
            },
            {
                "disease_id": "tomato_healthy",
                "disease_name": "Healthy",
                "crop": "Tomato",
                "scientific_description": "The leaf shows no symptoms of disease. Photosynthesis and physiological parameters are optimal.",
                "symptoms": ["Leaves have uniform green color."],
                "causes": ["Good ventilation", "Clean field"],
                "severity": "Low",
                "chemical_treatment": [],
                "organic_treatment": [],
                "preventive_measures": ["Continue field monitoring"],
                "expected_recovery_time": "N/A",
                "safety_instructions": []
            }
        ]

    def _get_seed_market_rates(self):
        records = []
        base_date = datetime.utcnow()
        hubs = [
            {"state": "Maharashtra", "district": "Pune", "market": "Pune (APMC)"},
            {"state": "Maharashtra", "district": "Nashik", "market": "Lasalgaon"},
            {"state": "Punjab", "district": "Ludhiana", "market": "Khanna Mandi"},
            {"state": "Punjab", "district": "Amritsar", "market": "Amritsar Mandi"},
            {"state": "Uttar Pradesh", "district": "Agra", "market": "Agra APMC"},
            {"state": "Uttar Pradesh", "district": "Lucknow", "market": "Lucknow APMC"},
            {"state": "Karnataka", "district": "Bengaluru", "market": "Yeshwanthpur APMC"},
            {"state": "Haryana", "district": "Karnal", "market": "Karnal Mandi"}
        ]
        crops = {
            "Tomato": 2200,
            "Potato": 1400,
            "Corn": 1800,
            "Grape": 4800,
            "Apple": 6500
        }
        for hub in hubs:
            for crop, base_price in crops.items():
                current_price = base_price
                for day in range(90, -1, -1):
                    record_date = base_date - timedelta(days=day)
                    current_price = current_price + random.choice([-30, -10, 10, 30])
                    records.append({
                        "state": hub["state"],
                        "district": hub["district"],
                        "market": hub["market"],
                        "commodity": crop,
                        "min_price": round(current_price - 100, 2),
                        "max_price": round(current_price + 100, 2),
                        "modal_price": round(current_price, 2),
                        "date": record_date
                    })
        return records

class Database:
    client = None
    db = None

db_instance = Database()

async def connect_to_mongo():
    """Create database client connection."""
    logger.info("Connecting to MongoDB...")
    try:
        db_instance.client = AsyncIOMotorClient(settings.MONGODB_URL, serverSelectionTimeoutMS=2000)
        db_instance.db = db_instance.client[settings.DATABASE_NAME]
        # Ping check
        await db_instance.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB!")
    except Exception as e:
        logger.warning(
            f"Failed to connect to MongoDB: {e}. "
            f"ACTIVATING IN-MEMORY MOCK DATABASE FALLBACK SERVER."
        )
        # Load the mock database driver
        db_instance.client = None
        db_instance.db = MockDatabase()

async def close_mongo_connection():
    """Close database connection."""
    if db_instance.client:
        logger.info("Closing MongoDB connection...")
        db_instance.client.close()

def get_database():
    """Expose database helper."""
    return db_instance.db
