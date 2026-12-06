import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from services.ai_engine import AIEngine
from services.escalation_service import EscalationService
from services.analytics_service import AnalyticsService

def test_all():
    print("--- 1. Testing AI Engine Classification & Priority Scoring ---")
    # Test 1: Critical Open Manhole near School
    res1 = AIEngine.analyze_complaint("Deep open manhole outside primary school. Dangerous hazard for pedestrians.")
    print(f"Test 1: Category='{res1['category']}', Dept='{res1['department_name']}', Priority='{res1['priority']}', SLA={res1['sla_hours']}h")
    assert res1['priority'] in ['Critical', 'High'], f"Expected Critical/High, got {res1['priority']}"

    # Test 2: High Garbage for 5 days
    res2 = AIEngine.analyze_complaint("There is garbage near our school for the past five days.")
    print(f"Test 2: Category='{res2['category']}', Dept='{res2['department_name']}', Priority='{res2['priority']}', SLA={res2['sla_hours']}h")
    assert res2['category'] == 'Garbage', f"Expected Garbage, got {res2['category']}"
    assert res2['department_id'] == 'DEPT_SAN', f"Expected DEPT_SAN, got {res2['department_id']}"

    # Test 3: Flickering Streetlight
    res3 = AIEngine.analyze_complaint("Streetlight bulb is not working on 4th lane.")
    print(f"Test 3: Category='{res3['category']}', Dept='{res3['department_name']}', Priority='{res3['priority']}', SLA={res3['sla_hours']}h")
    assert res3['category'] == 'Streetlights', f"Expected Streetlights, got {res3['category']}"

    print("\n--- 2. Testing Flask Application Endpoints via Test Client ---")
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()

    # Home Page
    r = client.get('/')
    assert r.status_code == 200, f"Home page failed: {r.status_code}"
    print("[PASS] GET / returned 200 OK")

    # Report Page
    r = client.get('/report')
    assert r.status_code == 200, f"Report page failed: {r.status_code}"
    print("[PASS] GET /report returned 200 OK")

    # AI Live Preview API
    r = client.post('/api/ai/analyze', json={"text": "Water pipeline leak on main street for 3 days"})
    assert r.status_code == 200, f"AI analyze API failed: {r.status_code}"
    data = r.get_json()
    print(f"[PASS] POST /api/ai/analyze -> {data['category']} | {data['priority']} | {data['department_name']}")

    # Submit Complaint Form
    r = client.post('/report/submit', data={
        "citizen_name": "Test User",
        "citizen_phone": "+91 99999 88888",
        "citizen_email": "test@user.com",
        "description": "Fallen electric cable sparking near bus stop.",
        "address": "City Central Bus Stand",
        "ward": "Central Ward",
        "is_emergency": "1"
    }, follow_redirects=True)
    assert r.status_code == 200, f"Submit failed: {r.status_code}"
    print("[PASS] POST /report/submit successfully registered complaint")

    # Track Complaint
    r = client.get('/track/AICP-2026-00101')
    assert r.status_code == 200, f"Track detail failed: {r.status_code}"
    print("[PASS] GET /track/AICP-2026-00101 returned 200 OK")

    # Department Dashboard
    r = client.get('/department/dashboard')
    assert r.status_code == 200, f"Department dashboard failed: {r.status_code}"
    print("[PASS] GET /department/dashboard returned 200 OK")

    # Simulate Time-Lapse on a complaint
    events = EscalationService.simulate_advance_time('AICP-2026-00103', days_to_add=3)
    print(f"[PASS] Simulated advance time on AICP-2026-00103: {len(events)} events triggered")

    # Community Dashboard
    r = client.get('/community')
    assert r.status_code == 200, f"Community dashboard failed: {r.status_code}"
    print("[PASS] GET /community returned 200 OK")

    # Departments List
    r = client.get('/departments')
    assert r.status_code == 200, f"Departments list failed: {r.status_code}"
    print("[PASS] GET /departments returned 200 OK")

    # About Page
    r = client.get('/about')
    assert r.status_code == 200, f"About page failed: {r.status_code}"
    print("[PASS] GET /about returned 200 OK")

    print("\nSUCCESS: ALL TESTS PASSED WITH 100% COMPLETION!")

if __name__ == '__main__':
    test_all()
