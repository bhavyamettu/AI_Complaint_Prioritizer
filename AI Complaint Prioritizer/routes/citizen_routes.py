import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from werkzeug.utils import secure_filename

from database.db import get_db_connection, query_db, execute_db
from services.ai_engine import AIEngine
from services.escalation_service import EscalationService
from services.analytics_service import AnalyticsService
from config import Config
import json

citizen_bp = Blueprint('citizen', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@citizen_bp.route('/')
def home():
    """Home Page with quick report CTA, live stats ticker, and emergency button."""
    stats = AnalyticsService.get_summary_metrics()
    recent_resolved = AnalyticsService.get_recent_resolved_complaints(limit=4)
    departments = Config.DEPARTMENTS
    return render_template('index.html', stats=stats, recent_resolved=recent_resolved, departments=departments)

@citizen_bp.route('/report', methods=['GET'])
def report():
    """Complaint submission page with Type and Voice options, live AI preview."""
    is_emergency = request.args.get('emergency') == '1'
    prefill_category = request.args.get('category', '')
    return render_template('report.html', is_emergency=is_emergency, prefill_category=prefill_category, categories=Config.CATEGORIES)

@citizen_bp.route('/report/submit', methods=['POST'])
def submit_complaint():
    """Process complaint submission with AI analysis, photo upload, and DB storage."""
    citizen_name = request.form.get('citizen_name', '').strip() or 'Concerned Citizen'
    citizen_phone = request.form.get('citizen_phone', '').strip()
    citizen_email = request.form.get('citizen_email', '').strip()
    address = request.form.get('address', '').strip()
    ward = request.form.get('ward', 'Central Ward').strip()
    description = request.form.get('description', '').strip()
    voice_transcript = request.form.get('voice_transcript', '').strip()
    is_emergency = request.form.get('is_emergency') == '1'
    latitude = request.form.get('latitude', type=float) or 19.0760
    longitude = request.form.get('longitude', type=float) or 72.8777

    # If voice transcript exists and description is short, merge or use voice transcript
    complaint_text = description
    if voice_transcript and (not description or len(description) < len(voice_transcript)):
        complaint_text = voice_transcript
    elif voice_transcript and description:
        complaint_text = f"{description}\n(Voice Transcript: {voice_transcript})"

    if not complaint_text:
        flash("Please provide a description or use the voice recording feature.", "error")
        return redirect(url_for('citizen.report'))

    # Handle Photo Evidence Upload
    photo_filename = None
    if 'photo' in request.files:
        file = request.files['photo']
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            photo_filename = f"complaint_{uuid.uuid4().hex[:8]}.{ext}"
            os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(Config.UPLOAD_FOLDER, photo_filename))

    # Handle Voice File Upload if any
    voice_filename = None
    if 'voice_audio' in request.files:
        vfile = request.files['voice_audio']
        if vfile and vfile.filename and allowed_file(vfile.filename):
            ext = vfile.filename.rsplit('.', 1)[1].lower()
            voice_filename = f"voice_{uuid.uuid4().hex[:8]}.{ext}"
            os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
            vfile.save(os.path.join(Config.UPLOAD_FOLDER, voice_filename))

    # Run AI Analysis Engine
    ai_result = AIEngine.analyze_complaint(complaint_text, address, is_emergency)

    # Generate Unique Complaint ID: AICP-2026-XXXXX
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as total FROM complaints")
    count = cur.fetchone()['total'] + 101
    complaint_id = f"AICP-2026-{count:05d}"

    # Insert User if new
    cur.execute("SELECT user_id FROM users WHERE phone = ?", (citizen_phone,))
    user_row = cur.fetchone()
    if user_row:
        user_id = user_row['user_id']
    else:
        cur.execute("INSERT INTO users (name, phone, email, address) VALUES (?, ?, ?, ?)",
                    (citizen_name, citizen_phone, citizen_email, address))
        user_id = cur.lastrowid

    # Insert Complaint Record
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cur.execute("""
        INSERT INTO complaints (
            complaint_id, user_id, citizen_name, citizen_phone, citizen_email,
            title, description, voice_file, voice_transcript, photo_file,
            latitude, longitude, address, ward, category, department_id,
            priority, ai_confidence, ai_reasoning, ai_factors, status,
            sla_hours, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Submitted', ?, ?, ?)
    """, (
        complaint_id, user_id, citizen_name, citizen_phone, citizen_email,
        ai_result['suggested_title'], complaint_text, voice_filename, voice_transcript, photo_filename,
        latitude, longitude, address, ward, ai_result['category'], ai_result['department_id'],
        ai_result['priority'], ai_result['confidence'], ai_result['reasoning'],
        json.dumps(ai_result['factors']), ai_result['sla_hours'], now_str, now_str
    ))

    # Add initial lifecycle audit records
    cur.execute("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
        VALUES (?, 'Submitted', ?, 'Citizen', 'Complaint submitted by citizen via AI Prioritizer portal.', ?)
    """, (complaint_id, citizen_name, now_str))

    cur.execute("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
        VALUES (?, 'Department Assigned', 'AI Intelligent Router', 'Automated Dispatch', ?, ?)
    """, (complaint_id, f"Auto-classified as '{ai_result['category']}' with {ai_result['priority'].upper()} priority. Routed to {ai_result['department_name']} (SLA: {ai_result['sla_hours']} hours).", now_str))

    # Update status to Department Assigned
    cur.execute("UPDATE complaints SET status = 'Department Assigned' WHERE complaint_id = ?", (complaint_id,))

    conn.commit()
    conn.close()

    flash(f"Complaint registered successfully! Your Tracking ID is {complaint_id}", "success")
    return redirect(url_for('citizen.report_success', complaint_id=complaint_id))

@citizen_bp.route('/report/success/<complaint_id>')
def report_success(complaint_id):
    """Confirmation page with unique complaint ID, details, and tracking link."""
    complaint = query_db("""
        SELECT c.*, d.name as dept_name, d.icon as dept_icon, d.officer_name, d.phone as dept_phone
        FROM complaints c
        JOIN departments d ON c.department_id = d.department_id
        WHERE c.complaint_id = ?
    """, (complaint_id,), one=True)

    if not complaint:
        flash("Complaint not found.", "error")
        return redirect(url_for('citizen.home'))

    c_dict = dict(complaint)
    if c_dict.get('ai_factors'):
        c_dict['ai_factors'] = json.loads(c_dict['ai_factors'])

    return render_template('report_success.html', complaint=c_dict)

@citizen_bp.route('/track', methods=['GET'])
def track_search():
    """Citizen tracking lookup search page."""
    complaint_id = request.args.get('id', '').strip()
    if complaint_id:
        return redirect(url_for('citizen.track_detail', complaint_id=complaint_id))
    return render_template('track.html', complaint=None)

@citizen_bp.route('/track/<complaint_id>')
def track_detail(complaint_id):
    """Detailed visual 6-stage tracker with audit logs, reminders, and resolution proof."""
    complaint = query_db("""
        SELECT c.*, d.name as dept_name, d.icon as dept_icon, d.officer_name, d.officer_role, d.phone as dept_phone, d.email as dept_email
        FROM complaints c
        JOIN departments d ON c.department_id = d.department_id
        WHERE c.complaint_id = ?
    """, (complaint_id,), one=True)

    if not complaint:
        flash(f"Complaint ID '{complaint_id}' was not found. Please verify the ID.", "error")
        return render_template('track.html', complaint=None, searched_id=complaint_id)

    c_dict = dict(complaint)
    if c_dict.get('ai_factors'):
        c_dict['ai_factors'] = json.loads(c_dict['ai_factors'])

    # Fetch audit updates
    updates = query_db("""
        SELECT * FROM updates WHERE complaint_id = ? ORDER BY created_at ASC
    """, (complaint_id,))

    # Fetch reminders
    reminders = query_db("""
        SELECT * FROM reminders WHERE complaint_id = ? ORDER BY sent_at ASC
    """, (complaint_id,))

    # Stage mappings for 6-step progress bar
    stages = [
        {"key": "Submitted", "label": "Complaint Submitted", "icon": "📝"},
        {"key": "AI Analyzed", "label": "AI Prioritized", "icon": "🤖"},
        {"key": "Department Assigned", "label": "Department Assigned", "icon": "🏢"},
        {"key": "Accepted", "label": "Accepted by Officer", "icon": "📋"},
        {"key": "In Progress", "label": "Work in Progress", "icon": "🔄"},
        {"key": "Resolved", "label": "Issue Resolved", "icon": "✅"}
    ]

    status_order = ["Submitted", "AI Analyzed", "Department Assigned", "Accepted", "In Progress", "Resolved", "Citizen Confirmed"]
    current_idx = status_order.index(c_dict['status']) if c_dict['status'] in status_order else 0

    return render_template(
        'track.html',
        complaint=c_dict,
        updates=updates,
        reminders=reminders,
        stages=stages,
        current_status_idx=current_idx
    )

@citizen_bp.route('/track/<complaint_id>/confirm', methods=['POST'])
def confirm_resolution(complaint_id):
    """Citizen confirms resolution and closes the loop with satisfaction feedback."""
    feedback = request.form.get('feedback', 'Satisfied with resolution')
    rating = request.form.get('rating', '5')
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    execute_db("""
        UPDATE complaints 
        SET status = 'Citizen Confirmed', updated_at = ? 
        WHERE complaint_id = ?
    """, (now_str, complaint_id))

    execute_db("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, created_at)
        VALUES (?, 'Citizen Confirmed', 'Citizen', 'Citizen Confirmed', ?, ?)
    """, (complaint_id, f"Citizen confirmed satisfactory resolution (Rating: {rating}/5 stars). Remarks: {feedback}", now_str))

    flash("Thank you! Your feedback has been recorded and the complaint is successfully closed.", "success")
    return redirect(url_for('citizen.track_detail', complaint_id=complaint_id))
