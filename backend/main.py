import hashlib
import random
from typing import Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="AI Travel Itinerary Planner API")

# Predefined Destinations Catalog
DESTINATIONS = {
    "paris": {
        "name": "Paris, France",
        "lat": 48.8566,
        "lng": 2.3522,
        "advisory": "Use the Metro (RER) for fast transit. Keep an eye on pickpockets in crowded spots. Standard tip is included in bills, but rounding up 5-10% is appreciated for good service.",
        "weather": "Mild temp, seasonal showers. Carrying a compact umbrella is highly recommended.",
        "attractions": [
            {"name": "Eiffel Tower", "lat": 48.8584, "lng": 2.2945, "cost": 30, "desc": "Ascend the iconic wrought-iron tower for breathtaking panoramas of the City of Light."},
            {"name": "Louvre Museum", "lat": 48.8606, "lng": 2.3376, "cost": 22, "desc": "Explore vast galleries housing masterpieces like the Mona Lisa and Venus de Milo."},
            {"name": "Notre-Dame Cathedral", "lat": 48.8530, "lng": 2.3499, "cost": 0, "desc": "Marvel at the majestic Gothic facade and gargoyles on Île de la Cité."},
            {"name": "Arc de Triomphe & Champs-Élysées", "lat": 48.8738, "lng": 2.2950, "cost": 16, "desc": "Walk down the historical shopping avenue and ascend the grand triumphal arch."},
            {"name": "Sacré-Cœur & Montmartre", "lat": 48.8867, "lng": 2.3431, "cost": 8, "desc": "Wander the winding artist streets up to the hilltop white basilica overlooking Paris."}
        ]
    },
    "tokyo": {
        "name": "Tokyo, Japan",
        "lat": 35.6762,
        "lng": 139.6503,
        "advisory": "Buy a Suica/Pasmo card for easy train transfers. Tipping is strictly not allowed and considered rude. Maintain silence inside trains and carry small trash bags as street trash bins are rare.",
        "weather": "Vibrant temperate climate. Clear skies in autumn/winter, humid summers.",
        "attractions": [
            {"name": "Shibuya Crossing & Hachiko Statue", "lat": 35.6595, "lng": 139.7005, "cost": 0, "desc": "Witness the world's busiest pedestrian intersection and snap a photo of the loyal dog memorial."},
            {"name": "Senso-ji Temple (Asakusa)", "lat": 35.7148, "lng": 139.7967, "cost": 0, "desc": "Pass through the massive Kaminarimon Gate to visit Tokyo's oldest Buddhist temple."},
            {"name": "Tokyo Tower Observatory", "lat": 35.6586, "lng": 139.7454, "cost": 15, "desc": "Enjoy sweeping views of the metropolis with Mt. Fuji visible on clear mornings."},
            {"name": "Shinjuku Gyoen National Garden", "lat": 35.6852, "lng": 139.7101, "cost": 5, "desc": "Stroll through traditional Japanese gardens, tea houses, and tranquil ponds."},
            {"name": "Meiji Jingu Shrine", "lat": 35.6764, "lng": 139.6993, "cost": 0, "desc": "Find peace in the massive cedar forest surrounding this Shinto shrine dedicated to Emperor Meiji."}
        ]
    },
    "new york": {
        "name": "New York City, USA",
        "lat": 40.7128,
        "lng": -74.0060,
        "advisory": "The subway is the fastest way to get around NYC. standard tipping rate is 18-22% in restaurants. Buy broadway show tickets in advance or TKTS booths for discount pricing.",
        "weather": "Continental climate. Winters are chilly and snowy; summers are hot and humid.",
        "attractions": [
            {"name": "Times Square & Broadway", "lat": 40.7580, "lng": -73.9855, "cost": 0, "desc": "Immerse yourself in the neon billboards, street performers, and bustling theater district."},
            {"name": "Central Park Row Boats", "lat": 40.7829, "lng": -73.9664, "cost": 25, "desc": "Rent a rowboat at Loeb Boathouse and escape the city noise in NYC's expansive backyard."},
            {"name": "Statue of Liberty & Ellis Island", "lat": 40.6892, "lng": -74.0445, "cost": 24, "desc": "Board the ferry to Liberty Island to inspect the symbol of freedom up close."},
            {"name": "Empire State Building Observatory", "lat": 40.7484, "lng": -73.9857, "cost": 44, "desc": "Stand on the 86th-floor open-air deck to observe NYC's legendary skyline."},
            {"name": "Brooklyn Bridge Walkway", "lat": 40.7061, "lng": -73.9969, "cost": 0, "desc": "Walk across the historical suspended Gothic arches for gorgeous East River sunset views."}
        ]
    },
    "london": {
        "name": "London, United Kingdom",
        "lat": 51.5074,
        "lng": -0.1278,
        "advisory": "Tap your contactless card/phone on tube gates. Standing on the right of escalators is mandatory. Most museums are completely free; consider making optional donations.",
        "weather": "Temperate marine. Humid, frequent overcast days. Keep a jacket handy.",
        "attractions": [
            {"name": "Big Ben & Westminster Palace", "lat": 51.5007, "lng": -0.1246, "cost": 0, "desc": "Admire the famous Elizabeth Clock Tower and the cradle of British parliamentary history."},
            {"name": "Tower of London & Crown Jewels", "lat": 51.5081, "lng": -0.0759, "cost": 34, "desc": "Explore the medieval royal fortress and view the ceremonial regalia."},
            {"name": "British Museum Exhibits", "lat": 51.5194, "lng": -0.1270, "cost": 0, "desc": "Discover thousands of years of human history, featuring the Rosetta Stone and Parthenon sculptures."},
            {"name": "The London Eye Flight", "lat": 51.5033, "lng": -0.1195, "cost": 38, "desc": "Take a flight in the giant riverside cantilevered observation wheel."},
            {"name": "Buckingham Palace Guard Changing", "lat": 51.5014, "lng": -0.1419, "cost": 0, "desc": "Witness the classic military band parade and change of the royal guards."}
        ]
    },
    "rome": {
        "name": "Rome, Italy",
        "lat": 41.9028,
        "lng": 12.4964,
        "advisory": "Buy transit tickets at Tabacchi shops before boarding buses. Rome is full of free public water fountains (Nasoni). Guard your bags from pickpockets at busy metro lines.",
        "weather": "Mediterranean climate. Hot, sunny summers; cool, rainy winters.",
        "attractions": [
            {"name": "The Colosseum & Roman Forum", "lat": 41.8902, "lng": 12.4922, "cost": 22, "desc": "Step back in time inside the grand gladiatorial amphitheater and the heart of the Roman Empire."},
            {"name": "Trevi Fountain", "lat": 41.9009, "lng": 12.4833, "cost": 0, "desc": "Toss a coin into the gorgeous Baroque fountain to ensure your return to the Eternal City."},
            {"name": "Vatican Museums & Sistine Chapel", "lat": 41.9065, "lng": 12.4547, "cost": 26, "desc": "Admire the classical sculptures and Michelangelo's majestic ceiling frescoes."},
            {"name": "The Pantheon Dome", "lat": 41.8986, "lng": 12.4769, "cost": 5, "desc": "Marvel at the architectural genius of the ancient world's largest unreinforced concrete dome."},
            {"name": "Spanish Steps & Piazza di Spagna", "lat": 41.9059, "lng": 12.4828, "cost": 0, "desc": "Ascend the elegant monumental stairway linking the piazza to the Trinità dei Monti church."}
        ]
    }
}

class ItineraryRequest(BaseModel):
    destination: str
    days: int
    style: str # Adventure, Cultural, Relaxing, Foodie
    budget: float

def generate_procedural_itinerary(dest_query: str, days: int, style: str, budget: float) -> dict:
    dest_clean = dest_query.strip().lower()
    
    # 1. Check database first, else procedurally generate coordinates and details
    if dest_clean in DESTINATIONS:
        dest_info = DESTINATIONS[dest_clean]
    else:
        # Generate coordinates based on hash of string for consistency
        hash_val = int(hashlib.md5(dest_clean.encode()).hexdigest(), 16)
        lat = 30.0 + ((hash_val % 4000) / 100.0) - 20.0 # -10.0 to 50.0
        lng = 10.0 + ((hash_val % 6000) / 50.0) - 60.0  # -110.0 to 70.0
        
        dest_info = {
            "name": dest_query.title(),
            "lat": round(lat, 4),
            "lng": round(lng, 4),
            "advisory": f"Explore {dest_query.title()} by local metro/taxis. Adapt to local timings. Keep copies of travel document files online.",
            "weather": "Temperate conditions predicted. Pack seasonal apparel accordingly.",
            "attractions": [
                {"name": f"{dest_query.title()} Historic Center", "lat": lat + 0.005, "lng": lng - 0.003, "cost": 10, "desc": "Discover the heritage structures and local culture centers."},
                {"name": "Scenic Panoramic Viewpoint", "lat": lat - 0.008, "lng": lng + 0.012, "cost": 5, "desc": "Take panoramic pictures of the cityscape from a beautiful high spot."},
                {"name": "Downtown Shopping Bazaar", "lat": lat + 0.012, "lng": lng + 0.002, "cost": 0, "desc": "Wander colorful retail streets and sample fresh street foods."},
                {"name": "National Memorial Park", "lat": lat - 0.004, "lng": lng - 0.009, "cost": 0, "desc": "Stroll down pathways dedicated to natural foliage and historical legends."},
                {"name": "Local Art & Heritage Museum", "lat": lat + 0.008, "lng": lng - 0.007, "cost": 15, "desc": "Inspect exhibits tracing creative craft traditions and visual arts."}
            ]
        }

    # 2. Slice daily itinerary schedules
    attractions_list = dest_info["attractions"]
    num_days = min(max(days, 1), 5)
    
    daily_schedule = []
    
    # Cost structures based on style/days
    # Let's adjust daily food/hotel rates based on selected budget
    daily_lodging_rate = round(budget * 0.4 / num_days, 2)
    daily_dining_rate = round(budget * 0.25 / num_days, 2)
    daily_transit_rate = round(budget * 0.15 / num_days, 2)
    
    actual_activity_cost = 0
    
    for d in range(1, num_days + 1):
        # Pick 2 attractions for this day
        idx1 = (d * 2 - 2) % len(attractions_list)
        idx2 = (d * 2 - 1) % len(attractions_list)
        
        attr1 = attractions_list[idx1]
        attr2 = attractions_list[idx2]
        
        actual_activity_cost += attr1["cost"] + attr2["cost"]
        
        activities = [
            {
                "time": "Morning Activity",
                "title": attr1["name"],
                "desc": attr1["desc"],
                "cost": attr1["cost"],
                "lat": attr1["lat"],
                "lng": attr1["lng"]
            },
            {
                "time": "Lunch Break",
                "title": f"Local {style.capitalize()} Eatery",
                "desc": "Enjoy typical delicacies representing the culture of the area.",
                "cost": round(daily_dining_rate * 0.4, 2),
                "lat": attr1["lat"] + 0.001,
                "lng": attr1["lng"] - 0.001
            },
            {
                "time": "Afternoon Activity",
                "title": attr2["name"],
                "desc": attr2["desc"],
                "cost": attr2["cost"],
                "lat": attr2["lat"],
                "lng": attr2["lng"]
            },
            {
                "time": "Evening Leisure",
                "title": "Sunset Square Walk",
                "desc": "Stroll down pathways, listen to street musicians, and relax.",
                "cost": 0,
                "lat": attr2["lat"] - 0.002,
                "lng": attr2["lng"] + 0.002
            }
        ]
        
        daily_schedule.append({
            "day": d,
            "activities": activities
        })
        
    total_lodging = round(daily_lodging_rate * num_days, 2)
    total_dining = round(daily_dining_rate * num_days, 2)
    total_transit = round(daily_transit_rate * num_days, 2)
    
    total_estimated = total_lodging + total_dining + total_transit + actual_activity_cost
    
    budget_breakdown = {
        "lodging": total_lodging,
        "dining": total_dining,
        "activities": actual_activity_cost,
        "transportation": total_transit,
        "total_estimated": round(total_estimated, 2)
    }
    
    return {
        "destination_name": dest_info["name"],
        "center_lat": dest_info["lat"],
        "center_lng": dest_info["lng"],
        "advisory": dest_info["advisory"],
        "weather": dest_info["weather"],
        "days": num_days,
        "style": style,
        "budget_limit": budget,
        "budget_breakdown": budget_breakdown,
        "itinerary": daily_schedule
    }

@app.post("/api/plan")
def create_itinerary(payload: ItineraryRequest):
    if not payload.destination.strip():
        raise HTTPException(status_code=400, detail="Destination cannot be empty.")
    if payload.budget <= 0:
        raise HTTPException(status_code=400, detail="Budget limit must be greater than zero.")
        
    plan = generate_procedural_itinerary(payload.destination, payload.days, payload.style, payload.budget)
    return plan

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
if not FRONTEND_DIR.exists():
    FRONTEND_DIR = BASE_DIR / "frontend"

app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
