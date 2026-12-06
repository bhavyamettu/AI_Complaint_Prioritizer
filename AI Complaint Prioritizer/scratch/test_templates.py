import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import create_app
from flask import render_template
from config import Config

app = create_app()

with app.test_request_context():
    templates_to_test = [
        ('index.html', {'stats': {'total': 10, 'critical': 2, 'resolved': 5, 'resolution_rate': 50.0}, 'recent_resolved': [], 'departments': Config.DEPARTMENTS}),
        ('index.html', {'stats': {'total': 0, 'critical': 0, 'resolved': 0, 'resolution_rate': 100.0}, 'recent_resolved': [], 'departments': Config.DEPARTMENTS}),
        ('report.html', {'is_emergency': True, 'prefill_category': 'Garbage', 'categories': Config.CATEGORIES}),
        ('report.html', {'is_emergency': False, 'prefill_category': '', 'categories': Config.CATEGORIES}),
        ('report_success.html', {'complaint': {
            'complaint_id': 'AICP-2026-00101', 'status': 'Submitted', 'priority': 'Critical',
            'dept_name': 'Sanitation Department', 'dept_icon': '🗑️', 'officer_name': 'Rajesh Sharma',
            'sla_hours': 24, 'category': 'Garbage', 'ai_reasoning': 'Test reasoning'
        }}),
        ('track.html', {'complaint': None, 'searched_id': ''}),
        ('track.html', {
            'complaint': {
                'complaint_id': 'AICP-2026-00101', 'priority': 'Critical', 'status': 'In Progress',
                'is_escalated': 1, 'escalation_level': 1, 'title': 'Test title', 'address': 'Test address',
                'ward': 'Central Ward', 'dept_icon': '🗑️', 'dept_name': 'Sanitation',
                'officer_name': 'Rajesh', 'dept_phone': '123', 'escalation_target': 'Senior Officer',
                'description': 'Desc', 'voice_transcript': 'Voice', 'photo_file': 'photo.jpg',
                'resolution_notes': 'Notes', 'resolution_proof': 'proof.jpg', 'assigned_worker': 'Worker'
            },
            'stages': [
                {"key": "Submitted", "label": "Complaint Submitted", "icon": "📝"},
                {"key": "AI Analyzed", "label": "AI Prioritized", "icon": "🤖"},
                {"key": "Department Assigned", "label": "Department Assigned", "icon": "🏢"},
                {"key": "Accepted", "label": "Accepted by Officer", "icon": "📋"},
                {"key": "In Progress", "label": "Work in Progress", "icon": "🔄"},
                {"key": "Resolved", "label": "Issue Resolved", "icon": "✅"}
            ],
            'current_status_idx': 4,
            'updates': [],
            'reminders': []
        }),
        ('department_dashboard.html', {
            'complaints': [
                {'complaint_id': 'AICP-2026-00101', 'title': 'Test 1', 'description': 'Desc', 'ward': 'Ward 1', 'address': 'Addr', 'priority': 'Critical', 'dept_icon': '🗑️', 'dept_name': 'Sanitation', 'status': 'Submitted', 'is_escalated': 0, 'escalation_level': 0, 'reminder_count': 0, 'sla_hours': 24, 'assigned_worker': None},
                {'complaint_id': 'AICP-2026-00102', 'title': 'Test 2', 'description': 'Desc', 'ward': 'Ward 2', 'address': 'Addr', 'priority': 'High', 'dept_icon': '🛣️', 'dept_name': 'Roads', 'status': 'Accepted', 'is_escalated': 1, 'escalation_level': 1, 'reminder_count': 2, 'sla_hours': 48, 'assigned_worker': 'Worker A'},
                {'complaint_id': 'AICP-2026-00103', 'title': 'Test 3', 'description': 'Desc', 'ward': 'Ward 3', 'address': 'Addr', 'priority': 'Low', 'dept_icon': '🌊', 'dept_name': 'Drainage', 'status': 'In Progress', 'is_escalated': 0, 'escalation_level': 0, 'reminder_count': 0, 'sla_hours': 120, 'assigned_worker': 'Worker B'},
                {'complaint_id': 'AICP-2026-00104', 'title': 'Test 4', 'description': 'Desc', 'ward': 'Ward 4', 'address': 'Addr', 'priority': 'Medium', 'dept_icon': '💡', 'dept_name': 'Electrical', 'status': 'Resolved', 'is_escalated': 0, 'escalation_level': 0, 'reminder_count': 0, 'sla_hours': 72, 'assigned_worker': 'Worker C'},
            ],
            'stats': {'critical': 1, 'high': 1, 'medium': 1, 'low': 1, 'escalated': 1, 'resolved': 1},
            'current_dept_id': 'ALL',
            'departments': Config.DEPARTMENTS,
            'priority_filter': '',
            'status_filter': '',
            'search_query': ''
        }),
        ('department_detail.html', {
            'complaint': {
                'complaint_id': 'AICP-2026-00101', 'title': 'Test 1', 'description': 'Desc', 'ward': 'Ward 1',
                'address': 'Addr', 'priority': 'Critical', 'dept_icon': '🗑️', 'dept_name': 'Sanitation',
                'status': 'Submitted', 'is_escalated': 1, 'escalation_level': 1, 'escalation_target': 'Senior',
                'simulated_days_offset': 2, 'reminder_count': 1, 'ai_confidence': 0.85, 'category': 'Garbage',
                'sla_hours': 24, 'ai_factors': {'hazard_risk_score': 50, 'vulnerability_score': 20, 'duration_factor': 10},
                'ai_reasoning': 'Reason', 'citizen_name': 'Ramesh', 'citizen_phone': '123', 'citizen_email': 'a@b.com',
                'voice_transcript': 'Voice', 'photo_file': 'photo.jpg', 'assigned_worker': 'Worker',
                'resolution_notes': 'Notes', 'resolution_proof': 'proof.jpg', 'created_at': '2026-01-01 10:00:00'
            },
            'updates': [],
            'reminders': []
        }),
        ('departments_list.html', {'departments': Config.DEPARTMENTS, 'leaderboard': []}),
        ('department_login.html', {'departments': Config.DEPARTMENTS}),
        ('community_dashboard.html', {
            'stats': {'total': 10, 'critical': 2, 'resolved': 5, 'resolution_rate': 50.0, 'category_breakdown': [{'category': 'Garbage', 'count': 5}]},
            'leaderboard': [{'icon': '🗑️', 'name': 'Sanitation', 'officer_name': 'Rajesh', 'total_received': 5, 'resolved_count': 3, 'active_critical': 1, 'escalated_count': 0, 'rate': 60.0}],
            'recent_resolved': [{'complaint_id': 'AICP-2026-00101', 'title': 'Test', 'address': 'Addr', 'dept_name': 'Sanitation', 'resolution_notes': 'Fixed'}],
            'map_data': [{'complaint_id': 'AICP-2026-00101', 'title': 'Test', 'category': 'Garbage', 'priority': 'Critical', 'status': 'In Progress', 'latitude': 19.07, 'longitude': 72.87}],
            'departments': Config.DEPARTMENTS
        }),
        ('community_dashboard.html', {
            'stats': {'total': 0, 'critical': 0, 'resolved': 0, 'resolution_rate': 100.0, 'category_breakdown': []},
            'leaderboard': [],
            'recent_resolved': [],
            'map_data': [],
            'departments': Config.DEPARTMENTS
        }),
        ('about.html', {'departments': Config.DEPARTMENTS, 'sla_hours': Config.SLA_HOURS}),
        ('base.html', {'not_found': True})
    ]

    for tmpl, ctx in templates_to_test:
        try:
            rendered = render_template(tmpl, **ctx)
            print(f"[PASS] {tmpl} rendered successfully ({len(rendered)} bytes)")
        except Exception as e:
            print(f"[FAIL] {tmpl}: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
