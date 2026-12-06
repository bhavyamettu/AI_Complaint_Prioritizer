import re
import json
from config import Config

class AIEngine:
    """
    Intelligent AI Engine for Complaint Categorization, Department Prediction,
    Multi-Factor Priority Scoring, and Duplicate Detection.
    """

    CATEGORY_KEYWORDS = {
        "Garbage": {
            "keywords": ["garbage", "trash", "waste", "dump", "dustbin", "litter", "rubbish", "debris", "smell", "stench", "rotting", "uncollected", "refuse", "sanitation", "cleanliness", "scrap", "scrap collecting", "scrap collection", "junk", "scrap metal", "rubble", "recycling", "e-waste", "dump yard", "bin overflowing"],
            "dept_id": "DEPT_SAN",
            "default_priority": "Medium"
        },
        "Roads": {
            "keywords": ["pothole", "potholes", "road", "roads", "asphalt", "tar", "cracked road", "broken road", "bridge", "flyover", "speed breaker", "divider", "pavement", "footpath", "sidewalk", "caved in"],
            "dept_id": "DEPT_ROADS",
            "default_priority": "Medium"
        },
        "Drainage": {
            "keywords": ["drain", "drainage", "waterlogging", "waterlogged", "clogged drain", "stormwater", "overflowing drain", "flood", "flooding", "stagnant water", "gutter", "monsoon"],
            "dept_id": "DEPT_DRAIN",
            "default_priority": "High"
        },
        "Water supply": {
            "keywords": ["water supply", "no water", "low pressure", "pipeline", "pipe leak", "drinking water", "water contamination", "dirty water", "water burst", "tanker", "tap water", "water shortage"],
            "dept_id": "DEPT_WATER",
            "default_priority": "High"
        },
        "Streetlights": {
            "keywords": ["streetlight", "street light", "lamp post", "dark street", "light pole", "bulb fused", "flickering light", "no lights on road", "dark alley"],
            "dept_id": "DEPT_ELEC",
            "default_priority": "Medium"
        },
        "Electricity": {
            "keywords": ["electricity", "power cut", "power outage", "transformer", "spark", "sparking", "live wire", "hanging wire", "electric pole", "short circuit", "high voltage", "electrocution"],
            "dept_id": "DEPT_ELEC",
            "default_priority": "Critical"
        },
        "Sewage": {
            "keywords": ["sewage", "sewer", "manhole", "open manhole", "manhole cover", "sewage overflow", "septic", "foul smell", "drain pipe", "underground sewer"],
            "dept_id": "DEPT_SEW",
            "default_priority": "Critical"
        },
        "Public toilets": {
            "keywords": ["toilet", "public toilet", "urinal", "washroom", "restroom", "sulabh", "sanitary", "unhygienic toilet", "choked toilet"],
            "dept_id": "DEPT_SAN",
            "default_priority": "Medium"
        },
        "Traffic": {
            "keywords": ["traffic", "traffic signal", "signal broken", "traffic jam", "congestion", "illegal parking", "blocking road", "wrong side", "zebra crossing", "traffic police", "gridlock"],
            "dept_id": "DEPT_TRAF",
            "default_priority": "Medium"
        },
        "Public safety": {
            "keywords": ["safety", "hazard", "danger", "open trench", "collapse", "falling wall", "gas leak", "fire hazard", "construction hazard", "unbarricaded", "death trap", "emergency"],
            "dept_id": "DEPT_SAFETY",
            "default_priority": "Critical"
        },
        "Parks": {
            "keywords": ["park", "garden", "tree", "fallen tree", "overgrown grass", "children park", "playground", "swing broken", "bench broken", "greenery", "horticulture", "branch falling"],
            "dept_id": "DEPT_PARKS",
            "default_priority": "Low"
        },
        "Stray animals": {
            "keywords": ["stray dog", "stray dogs", "dog bite", "rabid dog", "cattle", "cows on road", "monkey menace", "animal carcass", "dead animal", "stray cattle", "dog attack"],
            "dept_id": "DEPT_ANIMAL",
            "default_priority": "High"
        },
        "Pollution": {
            "keywords": ["pollution", "smoke", "toxic fumes", "industrial waste", "chemical smell", "noise pollution", "loudspeaker", "air quality", "illegal burning", "plastic burning"],
            "dept_id": "DEPT_ENV",
            "default_priority": "Medium"
        }
    }

    CRITICAL_TRIGGERS = [
        "open manhole", "live wire", "hanging wire", "sparking transformer", "gas leak",
        "electrocution", "fatal", "death trap", "imminent collapse", "bridge crack",
        "flooded hospital", "school zone danger", "fire hazard", "poisonous", "chemical leak"
    ]

    HIGH_TRIGGERS = [
        "school", "hospital", "elderly", "children", "past 5 days", "past 4 days", "past 3 days",
        "past week", "for days", "days ago", "contaminated water", "no water for", "overflowing",
        "dog bite", "dog pack", "main road blocked", "arterial road", "heavy traffic", "epidemic", "dengue"
    ]

    LOCATION_RISK_MULTIPLIERS = {
        "school": 25,
        "hospital": 30,
        "market": 20,
        "railway station": 25,
        "bus stand": 20,
        "highway": 20,
        "kindergarten": 25,
        "clinic": 20,
        "main road": 15
    }

    @classmethod
    def analyze_complaint(cls, text, address="", is_emergency=False, cluster_count=1):
        """
        Full AI pipeline: Extracts intent, category, department routing, priority score,
        explainable reasoning, and factors.
        """
        full_text = (text + " " + address).lower()
        
        # 1. Category Classification
        category_scores = {}
        for cat, data in cls.CATEGORY_KEYWORDS.items():
            score = 0
            for kw in data["keywords"]:
                if kw in full_text:
                    score += 2 if f" {kw} " in f" {full_text} " else 1
            if score > 0:
                category_scores[cat] = score
        
        if category_scores:
            predicted_category = max(category_scores, key=category_scores.get)
            confidence = min(0.98, 0.65 + (category_scores[predicted_category] * 0.08))
        else:
            predicted_category = "Other"
            confidence = 0.50

        # 2. Department Prediction
        category_info = cls.CATEGORY_KEYWORDS.get(predicted_category)
        if category_info:
            predicted_dept_id = category_info["dept_id"]
        else:
            predicted_dept_id = "DEPT_SAFETY"

        dept_obj = next((d for d in Config.DEPARTMENTS if d["id"] == predicted_dept_id), Config.DEPARTMENTS[0])
        predicted_dept_name = dept_obj["name"]

        # 3. Multi-Factor Priority Scoring
        base_severity_score = 30
        hazard_risk_score = 0
        vulnerability_score = 0
        duration_factor = 0
        reasons = []

        # Emergency override check
        if is_emergency:
            hazard_risk_score += 60
            reasons.append("🚨 Emergency Fast-Track option activated by citizen.")

        # Critical Hazard Triggers
        matched_critical = [trig for trig in cls.CRITICAL_TRIGGERS if trig in full_text]
        if matched_critical:
            hazard_risk_score += 55
            reasons.append(f"Severe public safety risk detected ({', '.join(matched_critical[:2])}).")

        # High Urgency Triggers
        matched_high = [trig for trig in cls.HIGH_TRIGGERS if trig in full_text]
        if matched_high:
            hazard_risk_score += 25
            reasons.append(f"High-impact risk factors detected ({', '.join(matched_high[:2])}).")

        # Vulnerable / High-Density Location Multiplier
        for loc, boost in cls.LOCATION_RISK_MULTIPLIERS.items():
            if loc in full_text:
                vulnerability_score += boost
                reasons.append(f"Proximity to high-density/vulnerable zone: '{loc.title()}'.")
                break

        # Duration & Stagnation Detection
        duration_matches = re.findall(r'(\d+)\s*(days?|weeks?|months?|hours?)', full_text)
        if duration_matches:
            num, unit = int(duration_matches[0][0]), duration_matches[0][1]
            if 'day' in unit and num >= 3:
                duration_factor += min(30, num * 5)
                reasons.append(f"Persistent unaddressed issue reported for {num} {unit}.")
            elif 'week' in unit:
                duration_factor += min(35, num * 15)
                reasons.append(f"Severe stagnation: unresolved for {num} {unit}.")

        # Cluster Boost
        if cluster_count > 1:
            reasons.append(f"Multiple citizens ({cluster_count}) reported similar issues in this vicinity.")

        # Compute total composite priority score (0 - 100)
        total_score = base_severity_score + hazard_risk_score + vulnerability_score + duration_factor + (cluster_count * 5)

        if total_score >= 80 or matched_critical or is_emergency:
            priority = "Critical"
            sla_hours = Config.SLA_HOURS["Critical"]
        elif total_score >= 55 or matched_high:
            priority = "High"
            sla_hours = Config.SLA_HOURS["High"]
        elif total_score >= 35:
            priority = "Medium"
            sla_hours = Config.SLA_HOURS["Medium"]
        else:
            priority = "Low"
            sla_hours = Config.SLA_HOURS["Low"]

        if not reasons:
            reasons.append(f"Standard civic maintenance request under {predicted_category}.")

        ai_reasoning = f"Classified as {priority.upper()} priority based on {', '.join(reasons)}. Automatically routed to {predicted_dept_name} with a strict {sla_hours}-hour SLA."

        ai_factors = {
            "total_score": min(100, total_score),
            "hazard_risk_score": hazard_risk_score,
            "vulnerability_score": vulnerability_score,
            "duration_factor": duration_factor,
            "cluster_count": cluster_count,
            "reasons": reasons,
            "sla_hours": sla_hours
        }

        # Generate a concise title if not provided
        suggested_title = cls.generate_title(text, predicted_category)

        return {
            "category": predicted_category,
            "department_id": predicted_dept_id,
            "department_name": predicted_dept_name,
            "priority": priority,
            "sla_hours": sla_hours,
            "confidence": round(confidence, 2),
            "reasoning": ai_reasoning,
            "factors": ai_factors,
            "suggested_title": suggested_title
        }

    @staticmethod
    def generate_title(text, category):
        """Generates a neat 4-8 word title from complaint description"""
        cleaned = re.sub(r'[^\w\s]', ' ', text).strip()
        words = cleaned.split()
        if len(words) <= 7:
            return " ".join(words).capitalize()
        return f"{category}: " + " ".join(words[:6]).capitalize() + "..."
