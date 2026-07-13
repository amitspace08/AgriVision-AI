import asyncio
import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

# Load env vars
load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "agrivision_ai")

# 1. Disease and Treatment metadata
DISEASES_DATA = [
    {
        "disease_id": "tomato_early_blight",
        "disease_name": "Tomato Early Blight",
        "crop": "Tomato",
        "scientific_description": "Tomato Early Blight is caused by the fungus Alternaria solani. It affects leaves, stems, and fruits, leading to defoliation and severe yield loss in warm and humid conditions.",
        "symptoms": [
            "Concentric rings (target board pattern) on older leaves.",
            "Yellowing halos surrounding the dark brown spots.",
            "Stem lesions and dark, leathery spots on fruit near the stem."
        ],
        "causes": [
            "High relative humidity (above 85%) and warm temperatures.",
            "Spores overwintering in crop residues left on soil surfaces.",
            "Splashing rainwater or overhead irrigation spreading spores."
        ],
        "severity": "Medium",
        "chemical_treatment": [
            {"name": "Chlorothalonil Fungicide", "instructions": "Apply chlorothalonil-based fungicide at 7-10 day intervals starting at the first sign of disease."},
            {"name": "Mancozeb 75% WP", "instructions": "Mix 2g per liter of water and spray thoroughly on the crop foliage."}
        ],
        "organic_treatment": [
            {"name": "Copper Octanoate (Soap)", "instructions": "Apply organic copper soap spray every 7 days during warm, humid weather."},
            {"name": "Neem Oil Spray", "instructions": "Spray cold-pressed neem oil (1% concentration) to suppress spore germination on leaves."}
        ],
        "preventive_measures": [
            "Rotate crops with non-solanaceous plants every 3 years.",
            "Prune lower leaves to enhance air circulation and reduce dampness.",
            "Water at the base of the plant rather than using overhead sprinklers."
        ],
        "expected_recovery_time": "10-14 days",
        "safety_instructions": [
            "Always wear gloves and masks when spraying fungicides.",
            "Maintain a 7-day pre-harvest interval (PHI) after chemical applications."
        ]
    },
    {
        "disease_id": "tomato_late_blight",
        "disease_name": "Tomato Late Blight",
        "crop": "Tomato",
        "scientific_description": "Late Blight is a destructive disease caused by the oomycete Phytophthora infestans. Under cool and wet conditions, it can destroy entire fields within days.",
        "symptoms": [
            "Large, dark, water-soaked spots on leaves that turn brown-black.",
            "White fuzzy growth on the underside of infected leaves in wet weather.",
            "Large, firm, greasy-looking golden-brown patches on green tomato fruit."
        ],
        "causes": [
            "Cool temperatures (15-22°C) combined with high humidity.",
            "Windblown sporangia travelling from neighboring infected tomato/potato fields.",
            "Continuous leaf wetness for more than 10-12 hours."
        ],
        "severity": "High",
        "chemical_treatment": [
            {"name": "Metalaxyl + Mancozeb (Ridomil Gold)", "instructions": "Spray Ridomil Gold (2.5g/L) immediately upon detection. Repeat after 12 days if wet weather persists."},
            {"name": "Copper Oxychloride 50% WP", "instructions": "Apply at 3g/L of water to provide defensive surface protection."}
        ],
        "organic_treatment": [
            {"name": "Bordeaux Mixture (1%)", "instructions": "Prepare fresh Bordeaux mixture and apply thoroughly over the plants as a protective spray."},
            {"name": "Bacillus subtilis Formulation", "instructions": "Apply bio-fungicides containing Bacillus subtilis to compete with and suppress oomycete growth."}
        ],
        "preventive_measures": [
            "Destroy and bury all volunteer plants and infected tomato residues.",
            "Ensure wide spacing between plants for rapid drying of foliage.",
            "Avoid overhead irrigation entirely."
        ],
        "expected_recovery_time": "14-21 days",
        "safety_instructions": [
            "Strictly follow dilution guides; excessive copper can burn leaves.",
            "Do not spray near water sources or during wind storms."
        ]
    },
    {
        "disease_id": "potato_late_blight",
        "disease_name": "Potato Late Blight",
        "crop": "Potato",
        "scientific_description": "Potato Late Blight, also caused by Phytophthora infestans, is famous for causing the Irish Potato Famine. It decays foliage and rots potato tubers inside the ground.",
        "symptoms": [
            "Water-soaked lesions on lower leaves which turn black and die.",
            "White mold growth on leaf undersides in high humidity.",
            "Dry brown rot extending into the flesh of harvested potato tubers."
        ],
        "causes": [
            "Infected seed tubers used during planting.",
            "Prolonged rainy spells or heavy morning dew.",
            "Optimal temperature of 16-20°C."
        ],
        "severity": "High",
        "chemical_treatment": [
            {"name": "Cymoxanil + Mancozeb", "instructions": "Apply at 2g per liter of water. It has curative properties if sprayed within 48 hours of infection."},
            {"name": "Dimethomorph", "instructions": "Spray at 1g/L for specialized control of downy mildews and late blight pathogens."}
        ],
        "organic_treatment": [
            {"name": "Copper Hydroxide", "instructions": "Use certified organic copper hydroxide spray at 2.5g/L to prevent spore penetration."},
            {"name": "Compost Tea", "instructions": "Spray aerated compost tea weekly to colonize leaf surfaces with beneficial microflora."}
        ],
        "preventive_measures": [
            "Use only certified disease-free seed tubers.",
            "Hill up potatoes well to protect developing tubers from washing spores.",
            "Remove and burn infected foliage 2 weeks before harvesting tubers."
        ],
        "expected_recovery_time": "14-20 days",
        "safety_instructions": [
            "Use protective clothing and respirator during chemical applications.",
            "Keep livestock out of sprayed areas for at least 48 hours."
        ]
    },
    {
        "disease_id": "grape_black_rot",
        "disease_name": "Grape Black Rot",
        "crop": "Grape",
        "scientific_description": "Black Rot, caused by Guignardia bidwellii, is a major threat to vineyards, especially in hot, humid climates. It shrivels grapes into hard black mummies.",
        "symptoms": [
            "Small, circular, cream-colored spots on leaves with dark brown borders.",
            "Black pinhead-sized fruiting bodies (pycnidia) inside leaf spots.",
            "Grapes turning soft, rotten, turning purple-black and shrivelling into hard mummies."
        ],
        "causes": [
            "Spores overwintering in grape mummies hanging on vines or on the ground.",
            "Splashing spring rains releasing spores onto new spring growth.",
            "Warm temperatures (21-27°C) and wet leaves."
        ],
        "severity": "High",
        "chemical_treatment": [
            {"name": "Myclobutanil", "instructions": "Spray systematic myclobutanil-based fungicide. It provides excellent control of black rot in grapevines."},
            {"name": "Tebuconazole", "instructions": "Apply at 1ml/L of water during pre-bloom and post-bloom stages."}
        ],
        "organic_treatment": [
            {"name": "Sulfur-Copper Spray", "instructions": "Apply combined organic sulfur-copper formulations at early bud break stages."},
            {"name": "Vineyard Sanitation", "instructions": "Manually prune out all mummified berries and infected canes, burying or burning them."}
        ],
        "preventive_measures": [
            "Keep grapes trained on high trellises to increase air flow and direct sunlight.",
            "Mow the vineyard floor to reduce humidity levels under the canopy.",
            "Prune wild grapevines within 100 meters of the vineyard."
        ],
        "expected_recovery_time": "15-25 days",
        "safety_instructions": [
            "Do not apply sulfur sprays within 2 weeks of oil sprays to prevent leaf burn.",
            "Observe pre-harvest restrictions; stop chemical sprays 14 days before harvest."
        ]
    },
    {
        "disease_id": "corn_rust",
        "disease_name": "Corn Common Rust",
        "crop": "Corn",
        "scientific_description": "Common Rust is caused by the fungus Puccinia sorghi. It is easily recognized by powdery cinnamon-brown pustules on both leaf surfaces.",
        "symptoms": [
            "Elongated, brick-red to cinnamon-brown powdery pustules on leaves.",
            "Severe yellowing and premature drying of corn leaves.",
            "Pustules turning black as the season ends and the fungus overwinters."
        ],
        "causes": [
            "Wind carrying rust spores from southern regions into the fields.",
            "Cool, damp conditions with high relative humidity (above 95%).",
            "Frequent morning dews."
        ],
        "severity": "Low",
        "chemical_treatment": [
            {"name": "Pyraclostrobin", "instructions": "Apply strobilurin fungicide if rust pustules appear on lower leaves before corn silking."},
            {"name": "Azoxystrobin", "instructions": "Spray at 1.5ml/L at early vegetative stages to prevent canopy spread."}
        ],
        "organic_treatment": [
            {"name": "Potassium Bicarbonate Spray", "instructions": "Mix 3g of potassium bicarbonate per liter of water and spray leaf surfaces to prevent rust colonization."},
            {"name": "Garlic Extract", "instructions": "Spray garlic-based organic formulations which act as natural anti-fungal deterrents."}
        ],
        "preventive_measures": [
            "Plant rust-resistant corn hybrids.",
            "Plant early in the spring to bypass peak windblown spore seasons.",
            "Balance nitrogen fertilizers; excessive nitrogen creates succulent leaves vulnerable to rust."
        ],
        "expected_recovery_time": "7-12 days",
        "safety_instructions": [
            "Avoid inhaling rust spores or dry chemical powders.",
            "Wear eye protection when spraying over tall corn plants."
        ]
    },
    {
        "disease_id": "healthy",
        "disease_name": "Healthy",
        "crop": "All",
        "scientific_description": "The leaf shows no symptoms of disease. Photosynthesis and physiological parameters are optimal.",
        "symptoms": [
            "Leaves have uniform green color according to crop variety.",
            "No spots, wilting, powdery growth, or mechanical damage present.",
            "Strong leaf turgor and healthy stem attachments."
        ],
        "causes": [
            "Optimal watering, balanced fertilization, and good field sanitation.",
            "Adequate spacing and air circulation.",
            "Usage of high-quality disease-resistant seeds."
        ],
        "severity": "Low",
        "chemical_treatment": [],
        "organic_treatment": [],
        "preventive_measures": [
            "Continue regular monitoring of fields twice a week.",
            "Apply balanced fertilizer ratios based on soil health cards.",
            "Practice preventive organic sprays (neem oil or compost tea) during humid seasons."
        ],
        "expected_recovery_time": "N/A - Plant is Healthy",
        "safety_instructions": []
    }
]

# 2. Mock Market Prices Generator
INDIAN_HUBS = [
    {"state": "Maharashtra", "district": "Pune", "market": "Pune (APMC)"},
    {"state": "Maharashtra", "district": "Nashik", "market": "Lasalgaon"},
    {"state": "Uttar Pradesh", "district": "Agra", "market": "Agra APMC"},
    {"state": "Uttar Pradesh", "district": "Lucknow", "market": "Lucknow APMC"},
    {"state": "Punjab", "district": "Amritsar", "market": "Amritsar Mandi"},
    {"state": "Punjab", "district": "Ludhiana", "market": "Khanna Mandi"}
]

COMMODITIES = {
    "Tomato": {"base": 2200, "volatility": 400},
    "Potato": {"base": 1400, "volatility": 150},
    "Grape": {"base": 4800, "volatility": 800},
    "Corn": {"base": 1800, "volatility": 120},
    "Apple": {"base": 6500, "volatility": 1000}
}

async def seed_database():
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]

    # Clean existing static collections
    print("Clearing 'diseases_treatments'...")
    await db.diseases_treatments.delete_many({})
    
    # Insert Diseases Metadata
    print("Seeding 'diseases_treatments'...")
    await db.diseases_treatments.insert_many(DISEASES_DATA)
    print(f"Seeded {len(DISEASES_DATA)} disease profiles.")

    # Clean existing market history
    print("Clearing 'market_history'...")
    await db.market_history.delete_many({})

    # Generate 90 days of price data for each combination
    print("Generating 90 days of simulated mandi prices...")
    market_records = []
    base_date = datetime.utcnow()

    for hub in INDIAN_HUBS:
        for crop, price_config in COMMODITIES.items():
            base_price = price_config["base"]
            vol = price_config["volatility"]
            
            # Start with a random walk price offset
            current_price = base_price + random.randint(-vol, vol)
            
            # Create a 90 days historical series
            for day in range(90, -1, -1):
                record_date = base_date - timedelta(days=day)
                
                # Apply daily minor price walk (random shift)
                price_shift = random.choice([-50, -25, 0, 25, 50, 75, -75])
                current_price = max(base_price - vol * 1.5, min(base_price + vol * 1.5, current_price + price_shift))
                
                # Generate random spread for min/max
                spread = random.randint(100, 300)
                min_price = round(current_price - (spread / 2), 2)
                max_price = round(current_price + (spread / 2), 2)
                modal_price = round(current_price, 2)
                
                market_records.append({
                    "state": hub["state"],
                    "district": hub["district"],
                    "market": hub["market"],
                    "commodity": crop,
                    "min_price": min_price,
                    "max_price": max_price,
                    "modal_price": modal_price,
                    "date": record_date
                })

    print(f"Inserting {len(market_records)} market records...")
    # Insert in chunks of 1000
    chunk_size = 1000
    for i in range(0, len(market_records), chunk_size):
        chunk = market_records[i:i + chunk_size]
        await db.market_history.insert_many(chunk)
    
    # Create indexes for performance
    print("Creating indexes on collections...")
    await db.users.create_index("email", unique=True)
    await db.predictions.create_index("user_id")
    await db.predictions.create_index("created_at")
    await db.diseases_treatments.create_index("disease_id", unique=True)
    await db.market_history.create_index([("state", 1), ("district", 1), ("market", 1), ("commodity", 1), ("date", -1)])

    print("Database seeding completed successfully!")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
