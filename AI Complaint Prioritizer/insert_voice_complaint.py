import sys
import os
import json
from database.db import get_db_connection
from services.ai_engine import AIEngine

def insert_voice_complaint():
    text = "I want to report something related to scrap... the scrap collecting is not good in our area."
    ai = AIEngine.analyze_complaint(text, "Sector 7, North Ward")
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as cnt FROM complaints")
    total = cur.fetchone()['cnt'] + 101
    cid = f"AICP-2026-{total:05d}"
    
    cur.execute("""
        INSERT INTO complaints (
            complaint_id, citizen_name, citizen_phone, title, description,
            voice_transcript, address, ward, category, department_id,
            priority, ai_confidence, ai_reasoning, ai_factors, status, sla_hours
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Department Assigned', ?)
    """, (
        cid, "Citizen Voice", "+91 98765 00123",
        "Irregular scrap and solid waste collection",
        text, text, "Near Community Market, North Ward", "North Ward",
        ai['category'], ai['department_id'], ai['priority'],
        ai['confidence'], ai['reasoning'], json.dumps(ai['factors']),
        ai['sla_hours']
    ))
    
    cur.execute("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks)
        VALUES (?, 'Submitted', 'Citizen Voice', 'Citizen', 'Spoken voice complaint recorded via audio recognition.')
    """, (cid,))
    
    cur.execute("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks)
        VALUES (?, 'Department Assigned', 'AI Intelligent Dispatcher', 'Automated Router', 'Auto-classified as Garbage/Scrap Waste and routed to Sanitation Department.')
    """, (cid,))
    
    conn.commit()
    conn.close()
    print(f"Registered voice complaint successfully! Tracking ID: {cid}")

if __name__ == '__main__':
    insert_voice_complaint()
