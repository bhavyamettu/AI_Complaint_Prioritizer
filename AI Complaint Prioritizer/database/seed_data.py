import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from database.db import get_db_connection, init_db
from config import Config
from services.ai_engine import AIEngine
from datetime import datetime, timedelta
import json
import os

def seed_database():
    init_db()
    conn = get_db_connection()
    cur = conn.cursor()

    # 1. Seed Departments
    for dept in Config.DEPARTMENTS:
        cur.execute("""
            INSERT OR REPLACE INTO departments (department_id, name, icon, officer_name, officer_role, email, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (dept['id'], dept['name'], dept['icon'], dept['officer'], dept['role'], dept['email'], dept['phone']))

    # Check if complaints exist; if so, skip seeding complaints
    cur.execute("SELECT COUNT(*) as cnt FROM complaints")
    count = cur.fetchone()['cnt']
    if count > 0:
        conn.commit()
        conn.close()
        print("Database already seeded with complaints.")
        return

    # 2. Seed Realistic Complaints
    sample_complaints = [
        {
            "id": "AICP-2026-00101",
            "citizen_name": "Aarav Sharma",
            "citizen_phone": "+91 98765 11001",
            "citizen_email": "aarav.s@email.com",
            "title": "Open manhole on main road near metro junction",
            "description": "Deep open manhole in a crowded area right outside the primary school and metro exit. Extreme danger of pedestrians or two-wheelers falling in. Needs immediate barricading and cover replacement.",
            "voice_file": None,
            "voice_transcript": None,
            "photo_file": "manhole_hazard.jpg",
            "address": "Opposite St. Xavier School, Metro Pillar 44, Central Ward",
            "ward": "Central Ward",
            "latitude": 19.0760,
            "longitude": 72.8777,
            "status": "In Progress",
            "assigned_worker": "Ramesh Kumar (Emergency Response Squad #4)",
            "simulated_days": 1,
            "is_emergency": True
        },
        {
            "id": "AICP-2026-00102",
            "citizen_name": "Meera Krishnan",
            "citizen_phone": "+91 98765 11002",
            "citizen_email": "meera.k@email.com",
            "title": "Severe garbage accumulation near school entrance",
            "description": "There is a massive pile of uncollected garbage near our local school for the past five days. Stench is unbearable, stray dogs are gathering, and children are at risk of infection.",
            "voice_file": None,
            "voice_transcript": "There is garbage near our school for the past five days.",
            "photo_file": "garbage_pile.jpg",
            "address": "Lane 4, Model Town Gate 2, North Ward",
            "ward": "North Ward",
            "latitude": 19.0880,
            "longitude": 72.8890,
            "status": "Accepted",
            "assigned_worker": "Sunil Sanitation Team #2",
            "simulated_days": 5,
            "is_emergency": False
        },
        {
            "id": "AICP-2026-00103",
            "citizen_name": "Vikram Malhotra",
            "citizen_phone": "+91 98765 11003",
            "citizen_email": "vikram.m@email.com",
            "title": "Major drinking water pipeline burst",
            "description": "Fresh drinking water pipeline ruptured on 3rd Cross Street. Thousands of liters of water are wasting every hour and surrounding houses have zero water supply since morning.",
            "voice_file": None,
            "voice_transcript": None,
            "photo_file": "pipe_burst.jpg",
            "address": "3rd Cross, Gandhi Nagar, West Ward",
            "ward": "West Ward",
            "latitude": 19.0620,
            "longitude": 72.8550,
            "status": "Department Assigned",
            "assigned_worker": "Pipeline Maintenance Unit #3",
            "simulated_days": 2,
            "is_emergency": False
        },
        {
            "id": "AICP-2026-00104",
            "citizen_name": "Pooja Deshmukh",
            "citizen_phone": "+91 98765 11004",
            "citizen_email": "pooja.d@email.com",
            "title": "Streetlight pole flickering and pitch dark alley",
            "description": "Streetlight pole #12 is not working at the corner of 5th Avenue. The area gets completely dark after 7 PM, creating safety concerns for women returning from work.",
            "voice_file": None,
            "voice_transcript": "Streetlight pole is completely off and dark since 2 days.",
            "photo_file": "streetlight_dark.jpg",
            "address": "Corner of 5th Avenue, South Ward",
            "ward": "South Ward",
            "latitude": 19.0450,
            "longitude": 72.8620,
            "status": "Submitted",
            "assigned_worker": None,
            "simulated_days": 0,
            "is_emergency": False
        },
        {
            "id": "AICP-2026-00105",
            "citizen_name": "Rohan Joshi",
            "citizen_phone": "+91 98765 11005",
            "citizen_email": "rohan.j@email.com",
            "title": "Broken tree branch obstructing children's park swing",
            "description": "Large branch snapped after yesterday's winds and is hanging over the playground swings in Shivaji Park. Needs to be safely pruned before kids use the playground.",
            "voice_file": None,
            "voice_transcript": None,
            "photo_file": "broken_tree.jpg",
            "address": "Shivaji Park Children's Section, East Ward",
            "ward": "East Ward",
            "latitude": 19.0540,
            "longitude": 72.8910,
            "status": "Resolved",
            "assigned_worker": "Horticulture Taskforce Unit #1",
            "resolution_proof": "tree_pruned_resolved.jpg",
            "resolution_notes": "Branch safely trimmed, swings inspected and cleared for public use.",
            "simulated_days": 1,
            "is_emergency": False
        },
        {
            "id": "AICP-2026-00106",
            "citizen_name": "Anil Soman",
            "citizen_phone": "+91 98765 11006",
            "citizen_email": "anil.s@email.com",
            "title": "Aggressive pack of stray dogs chasing commuters",
            "description": "Pack of 6 stray dogs barking aggressively and chasing two-wheelers and delivery riders near the market square. Two minor bites reported yesterday.",
            "voice_file": None,
            "voice_transcript": "Stray dogs attacking two wheelers in market area.",
            "photo_file": None,
            "address": "Main Market Complex, Central Ward",
            "ward": "Central Ward",
            "latitude": 19.0710,
            "longitude": 72.8790,
            "status": "In Progress",
            "assigned_worker": "Animal Squad & Veterinary Rescue",
            "simulated_days": 3,
            "is_emergency": False
        }
    ]

    for item in sample_complaints:
        # Run through AI Engine
        ai_res = AIEngine.analyze_complaint(item['description'], item['address'], item.get('is_emergency', False))
        
        now = datetime.now()
        created_time = now - timedelta(days=item.get('simulated_days', 0))
        resolved_time = now if item['status'] == 'Resolved' else None

        cur.execute("""
            INSERT INTO complaints (
                complaint_id, citizen_name, citizen_phone, citizen_email, title, description,
                voice_file, voice_transcript, photo_file, latitude, longitude, address, ward,
                category, department_id, priority, ai_confidence, ai_reasoning, ai_factors,
                status, assigned_worker, resolution_proof, resolution_notes, sla_hours,
                created_at, updated_at, resolved_at, simulated_days_offset
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item['id'], item['citizen_name'], item['citizen_phone'], item['citizen_email'],
            item['title'], item['description'], item['voice_file'], item['voice_transcript'],
            item['photo_file'], item['latitude'], item['longitude'], item['address'], item['ward'],
            ai_res['category'], ai_res['department_id'], ai_res['priority'], ai_res['confidence'],
            ai_res['reasoning'], json.dumps(ai_res['factors']), item['status'],
            item.get('assigned_worker'), item.get('resolution_proof'), item.get('resolution_notes'),
            ai_res['sla_hours'], created_time.strftime('%Y-%m-%d %H:%M:%S'),
            now.strftime('%Y-%m-%d %H:%M:%S'),
            resolved_time.strftime('%Y-%m-%d %H:%M:%S') if resolved_time else None,
            item.get('simulated_days', 0)
        ))

        # Initial submission audit update
        cur.execute("""
            INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
            VALUES (?, 'Submitted', ?, 'Citizen', 'Complaint submitted via AI Complaint Prioritizer.', ?)
        """, (item['id'], item['citizen_name'], created_time.strftime('%Y-%m-%d %H:%M:%S')))

        # If further status updates exist
        if item['status'] != 'Submitted':
            cur.execute("""
                INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
                VALUES (?, 'Department Assigned', 'AI Router', 'Automated Engine', ?, ?)
            """, (item['id'], f"Automatically routed to {ai_res['department_name']} with {ai_res['priority']} Priority.", (created_time + timedelta(minutes=2)).strftime('%Y-%m-%d %H:%M:%S')))

        if item['status'] in ['Accepted', 'In Progress', 'Resolved']:
            cur.execute("""
                INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
                VALUES (?, 'Accepted', 'Department Officer', 'Officer', ?, ?)
            """, (item['id'], f"Complaint accepted by {ai_res['department_name']}. Assigned to {item.get('assigned_worker', 'Field Team')}.", (created_time + timedelta(hours=3)).strftime('%Y-%m-%d %H:%M:%S')))

        if item['status'] in ['In Progress', 'Resolved']:
            cur.execute("""
                INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
                VALUES (?, 'In Progress', ?, 'Field Crew', 'Field inspection conducted and repairs underway.', ?)
            """, (item['id'], item.get('assigned_worker', 'Field Team'), (created_time + timedelta(hours=8)).strftime('%Y-%m-%d %H:%M:%S')))

        if item['status'] == 'Resolved':
            cur.execute("""
                INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, proof_photo, created_at)
                VALUES (?, 'Resolved', ?, 'Field Crew', ?, ?, ?)
            """, (item['id'], item.get('assigned_worker', 'Field Team'), item.get('resolution_notes', 'Issue resolved successfully.'), item.get('resolution_proof'), now.strftime('%Y-%m-%d %H:%M:%S')))

    conn.commit()
    conn.close()

    # Run escalation service on the seeded complaints to generate reminders/escalations for older items
    from services.escalation_service import EscalationService
    EscalationService.check_and_apply_escalations()
    print("Database successfully seeded with realistic municipal complaints and initial escalation states.")

if __name__ == '__main__':
    seed_database()
