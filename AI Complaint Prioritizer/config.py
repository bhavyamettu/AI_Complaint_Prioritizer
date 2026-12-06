
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
IS_VERCEL = os.environ.get("VERCEL") == "1"

class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "ai-complaint-prioritizer-secret-key-2026-super-secure"
    )

    # Database path
    DATABASE_PATH = (
        "/tmp/complaints.db"
        if IS_VERCEL
        else os.path.join(BASE_DIR, "database", "complaints.db")
    )

    # Upload directory
    UPLOAD_FOLDER = (
        "/tmp/uploads"
        if IS_VERCEL
        else os.path.join(BASE_DIR, "static", "uploads")
    )

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    ALLOWED_EXTENSIONS = {
        'png', 'jpg', 'jpeg', 'gif', 'webp',
        'mp4', 'mov', 'webm', 'mp3', 'wav', 'ogg'
    }

    # SLA Response Deadlines in hours
    SLA_HOURS = {
        'Critical': 24,
        'High': 48,
        'Medium': 72,
        'Low': 120
    }

    # Escalation Day thresholds
    ESCALATION_SCHEDULE = {
        'REMINDER_1_DAY': 2,
        'REMINDER_2_DAY': 3,
        'ESCALATION_LEVEL_1_DAY': 5,
        'ESCALATION_LEVEL_2_DAY': 7
    }

    # City Municipal Departments
    DEPARTMENTS = [
        {"id": "DEPT_SAN", "name": "Sanitation Department", "icon": "🗑️", "officer": "Rajesh Sharma", "role": "Chief Sanitation Inspector", "email": "sanitation@city.gov", "phone": "+91 98765 43210"},
        {"id": "DEPT_ROADS", "name": "Roads & Engineering", "icon": "🛣️", "officer": "Priya Varma", "role": "Executive Road Engineer", "email": "roads@city.gov", "phone": "+91 98765 43211"},
        {"id": "DEPT_DRAIN", "name": "Drainage Department", "icon": "🌊", "officer": "Vikram Patel", "role": "Stormwater Drainage Officer", "email": "drainage@city.gov", "phone": "+91 98765 43212"},
        {"id": "DEPT_WATER", "name": "Water Supply Department", "icon": "🚰", "officer": "Ananya Sen", "role": "Chief Hydrological Officer", "email": "watersupply@city.gov", "phone": "+91 98765 43213"},
        {"id": "DEPT_ELEC", "name": "Electrical Department", "icon": "💡", "officer": "Karthik Iyer", "role": "City Grid Superintendent", "email": "electrical@city.gov", "phone": "+91 98765 43214"},
        {"id": "DEPT_SEW", "name": "Sewerage Department", "icon": "🚽", "officer": "Sunil Mehta", "role": "Underground Sewerage Chief", "email": "sewerage@city.gov", "phone": "+91 98765 43215"},
        {"id": "DEPT_TRAF", "name": "Traffic Department", "icon": "🚦", "officer": "Neha Kulkarni", "role": "Deputy Commissioner of Traffic", "email": "traffic@city.gov", "phone": "+91 98765 43216"},
        {"id": "DEPT_ANIMAL", "name": "Animal Control", "icon": "🐕", "officer": "Amitabh Roy", "role": "Senior Veterinary Officer", "email": "animals@city.gov", "phone": "+91 98765 43217"},
        {"id": "DEPT_PARKS", "name": "Parks & Recreation", "icon": "🌳", "officer": "Deepa Nair", "role": "Horticulture Director", "email": "parks@city.gov", "phone": "+91 98765 43218"},
        {"id": "DEPT_ENV", "name": "Environmental Department", "icon": "🍃", "officer": "Rohan Deshmukh", "role": "Pollution Control Officer", "email": "environment@city.gov", "phone": "+91 98765 43219"},
        {"id": "DEPT_SAFETY", "name": "Public Safety Department", "icon": "🛡️", "officer": "Harish Rawat", "role": "City Safety Marshall", "email": "safety@city.gov", "phone": "+91 98765 43220"}
    ]

    # Categories and default department routing
    CATEGORIES = [
        {"id": "Garbage", "name": "Garbage & Waste Collection", "dept_id": "DEPT_SAN", "icon": "🗑️"},
        {"id": "Roads", "name": "Damaged Roads & Potholes", "dept_id": "DEPT_ROADS", "icon": "🛣️"},
        {"id": "Drainage", "name": "Drainage Blockage & Flooding", "dept_id": "DEPT_DRAIN", "icon": "🌊"},
        {"id": "Water supply", "name": "Water Supply & Leakage", "dept_id": "DEPT_WATER", "icon": "🚰"},
        {"id": "Streetlights", "name": "Streetlights & Illumination", "dept_id": "DEPT_ELEC", "icon": "💡"},
        {"id": "Electricity", "name": "Power Lines & Transformers", "dept_id": "DEPT_ELEC", "icon": "⚡"},
        {"id": "Sewage", "name": "Sewage Overflow & Manholes", "dept_id": "DEPT_SEW", "icon": "🕳️"},
        {"id": "Public toilets", "name": "Public Restrooms & Hygiene", "dept_id": "DEPT_SAN", "icon": "🚻"},
        {"id": "Traffic", "name": "Traffic Signals & Congestion", "dept_id": "DEPT_TRAF", "icon": "🚦"},
        {"id": "Public safety", "name": "Public Safety & Hazards", "dept_id": "DEPT_SAFETY", "icon": "🛡️"},
        {"id": "Parks", "name": "Parks, Trees & Greenery", "dept_id": "DEPT_PARKS", "icon": "🌳"},
        {"id": "Stray animals", "name": "Stray Animals & Bites", "dept_id": "DEPT_ANIMAL", "icon": "🐕"},
        {"id": "Pollution", "name": "Air, Noise & Water Pollution", "dept_id": "DEPT_ENV", "icon": "🏭"},
        {"id": "Other", "name": "General Civic Issues", "dept_id": "DEPT_SAFETY", "icon": "📋"}
    ]
