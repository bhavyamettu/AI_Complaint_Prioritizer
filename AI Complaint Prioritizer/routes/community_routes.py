from flask import Blueprint, render_template, jsonify
from services.analytics_service import AnalyticsService
from config import Config
from database.db import query_db

community_bp = Blueprint('community', __name__)

@community_bp.route('/community')
def community_dashboard():
    """Public community dashboard showing community issues breakdown, leaderboard, and resolution map."""
    stats = AnalyticsService.get_summary_metrics()
    leaderboard = AnalyticsService.get_department_leaderboard()
    recent_resolved = AnalyticsService.get_recent_resolved_complaints(limit=6)

    # Fetch complaints with coordinates for community map
    map_complaints = query_db("""
        SELECT complaint_id, title, category, priority, status, address, ward, latitude, longitude, created_at
        FROM complaints
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        ORDER BY created_at DESC
        LIMIT 50
    """)
    map_data = [dict(r) for r in map_complaints]

    return render_template(
        'community_dashboard.html',
        stats=stats,
        leaderboard=leaderboard,
        recent_resolved=recent_resolved,
        map_data=map_data,
        departments=Config.DEPARTMENTS
    )

@community_bp.route('/departments')
def departments_list():
    """Municipal Department Directory, SLAs, and Officer Contacts."""
    leaderboard = AnalyticsService.get_department_leaderboard()
    return render_template('departments_list.html', departments=Config.DEPARTMENTS, leaderboard=leaderboard)

@community_bp.route('/about')
def about_page():
    """About AI Complaint Prioritizer - Mission, Architecture & Escalation Rules."""
    return render_template('about.html', departments=Config.DEPARTMENTS, sla_hours=Config.SLA_HOURS)
