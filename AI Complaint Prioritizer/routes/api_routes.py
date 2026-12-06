from flask import Blueprint, request, jsonify
from services.ai_engine import AIEngine
from services.escalation_service import EscalationService
from services.analytics_service import AnalyticsService
from database.db import query_db, get_db_connection
import json

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/ai/analyze', methods=['POST'])
def analyze_preview():
    """
    Live AI analysis endpoint called asynchronously as user types or speaks.
    Returns category prediction, department routing, priority level, and explainable factors.
    """
    data = request.get_json() or {}
    text = data.get('text', '').strip()
    address = data.get('address', '').strip()
    is_emergency = data.get('is_emergency', False)

    if not text:
        return jsonify({
            "category": "Other",
            "department_id": "DEPT_SAN",
            "department_name": "Sanitation Department",
            "priority": "Medium",
            "confidence": 0.0,
            "reasoning": "Waiting for complaint description or voice input...",
            "factors": {},
            "suggested_title": ""
        })

    result = AIEngine.analyze_complaint(text, address, is_emergency)
    return jsonify(result)

@api_bp.route('/complaints/search', methods=['GET'])
def search_complaints():
    """Search complaints by keyword, ID, or ward."""
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])

    conn = get_db_connection()
    cur = conn.cursor()
    term = f"%{q}%"
    cur.execute("""
        SELECT complaint_id, title, category, priority, status, address, ward, created_at
        FROM complaints
        WHERE complaint_id LIKE ? OR title LIKE ? OR address LIKE ? OR category LIKE ?
        ORDER BY created_at DESC
        LIMIT 10
    """, (term, term, term, term))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

@api_bp.route('/metrics', methods=['GET'])
def get_metrics():
    """Returns current system metrics in JSON format."""
    stats = AnalyticsService.get_summary_metrics()
    return jsonify(stats)
