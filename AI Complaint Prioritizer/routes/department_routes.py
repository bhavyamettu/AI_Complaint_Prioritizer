import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename

from database.db import get_db_connection, query_db, execute_db
from services.escalation_service import EscalationService
from services.analytics_service import AnalyticsService
from config import Config
import json

department_bp = Blueprint('department', __name__, url_prefix='/department')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@department_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Department portal login / switcher."""
    if request.method == 'POST':
        dept_id = request.form.get('department_id', 'ALL')
        role = request.form.get('role', 'Officer')
        officer_name = request.form.get('officer_name', 'Municipal Officer')

        dept = next((d for d in Config.DEPARTMENTS if d['id'] == dept_id), None)
        session['dept_id'] = dept_id
        session['dept_name'] = dept['name'] if dept else 'All Municipal Departments (Central Admin)'
        session['dept_icon'] = dept['icon'] if dept else '🏛️'
        session['officer_name'] = officer_name if officer_name != 'Municipal Officer' else (dept['officer'] if dept else 'Central Admin')
        session['officer_role'] = role if role != 'Officer' else (dept['role'] if dept else 'Municipal Administrator')
        
        flash(f"Welcome, {session['officer_name']} ({session['dept_name']})", "success")
        return redirect(url_for('department.dashboard'))

    return render_template('department_login.html', departments=Config.DEPARTMENTS)

@department_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out from the Department Portal.", "info")
    return redirect(url_for('department.login'))

@department_bp.route('/dashboard')
def dashboard():
    """Department Dashboard with Priority Stat cards, Filterable Table & Kanban Board."""
    dept_id = session.get('dept_id', 'ALL')
    
    # Trigger escalation check automatically on dashboard view
    EscalationService.check_and_apply_escalations()

    # Get metrics
    filter_dept_id = None if dept_id == 'ALL' else dept_id
    stats = AnalyticsService.get_summary_metrics(filter_dept_id)

    # Fetch complaints based on department
    conn = get_db_connection()
    cur = conn.cursor()

    priority_filter = request.args.get('priority', '')
    status_filter = request.args.get('status', '')
    search_query = request.args.get('q', '').strip()

    sql = """
        SELECT c.*, d.name as dept_name, d.icon as dept_icon, d.officer_name as default_officer
        FROM complaints c
        JOIN departments d ON c.department_id = d.department_id
        WHERE 1=1
    """
    params = []

    if filter_dept_id:
        sql += " AND c.department_id = ?"
        params.append(filter_dept_id)

    if priority_filter:
        sql += " AND c.priority = ?"
        params.append(priority_filter)

    if status_filter == 'Escalated':
        sql += " AND c.is_escalated = 1 AND c.status NOT IN ('Resolved', 'Citizen Confirmed')"
    elif status_filter:
        sql += " AND c.status = ?"
        params.append(status_filter)

    if search_query:
        sql += " AND (c.complaint_id LIKE ? OR c.title LIKE ? OR c.description LIKE ? OR c.address LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])

    sql += " ORDER BY CASE c.priority WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END, c.is_escalated DESC, c.created_at DESC"

    cur.execute(sql, params)
    complaints = [dict(r) for r in cur.fetchall()]
    conn.close()

    # Parse AI factors JSON for badges
    for c in complaints:
        if c.get('ai_factors'):
            try:
                c['ai_factors'] = json.loads(c['ai_factors'])
            except Exception:
                c['ai_factors'] = {}

    return render_template(
        'department_dashboard.html',
        complaints=complaints,
        stats=stats,
        current_dept_id=dept_id,
        departments=Config.DEPARTMENTS,
        priority_filter=priority_filter,
        status_filter=status_filter,
        search_query=search_query
    )

@department_bp.route('/complaint/<complaint_id>')
def complaint_detail(complaint_id):
    """Deep-dive single complaint management view for department officers."""
    complaint = query_db("""
        SELECT c.*, d.name as dept_name, d.icon as dept_icon, d.officer_name as default_officer, d.email as dept_email, d.phone as dept_phone
        FROM complaints c
        JOIN departments d ON c.department_id = d.department_id
        WHERE c.complaint_id = ?
    """, (complaint_id,), one=True)

    if not complaint:
        flash("Complaint not found.", "error")
        return redirect(url_for('department.dashboard'))

    c_dict = dict(complaint)
    if c_dict.get('ai_factors'):
        try:
            c_dict['ai_factors'] = json.loads(c_dict['ai_factors'])
        except Exception:
            c_dict['ai_factors'] = {}

    updates = query_db("SELECT * FROM updates WHERE complaint_id = ? ORDER BY created_at ASC", (complaint_id,))
    reminders = query_db("SELECT * FROM reminders WHERE complaint_id = ? ORDER BY sent_at ASC", (complaint_id,))

    return render_template('department_detail.html', complaint=c_dict, updates=updates, reminders=reminders)

@department_bp.route('/complaint/<complaint_id>/update-status', methods=['POST'])
def update_status(complaint_id):
    """Change complaint status, assign workers, and upload resolution proof."""
    new_status = request.form.get('status')
    remarks = request.form.get('remarks', '').strip()
    assigned_worker = request.form.get('assigned_worker', '').strip()
    actor_name = session.get('officer_name', 'Department Officer')
    actor_role = session.get('officer_role', 'Officer')
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Handle Resolution Proof photo upload
    proof_filename = None
    if 'proof_photo' in request.files:
        file = request.files['proof_photo']
        if file and file.filename and allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            proof_filename = f"proof_{uuid.uuid4().hex[:8]}.{ext}"
            os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
            file.save(os.path.join(Config.UPLOAD_FOLDER, proof_filename))

    conn = get_db_connection()
    cur = conn.cursor()

    if new_status == 'Resolved':
        cur.execute("""
            UPDATE complaints 
            SET status = 'Resolved', resolution_proof = COALESCE(?, resolution_proof),
                resolution_notes = ?, resolved_at = ?, updated_at = ?
            WHERE complaint_id = ?
        """, (proof_filename, remarks, now_str, now_str, complaint_id))
    else:
        cur.execute("""
            UPDATE complaints 
            SET status = ?, assigned_worker = COALESCE(NULLIF(?, ''), assigned_worker), updated_at = ?
            WHERE complaint_id = ?
        """, (new_status, assigned_worker, now_str, complaint_id))

    # Add audit log
    cur.execute("""
        INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks, proof_photo, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (complaint_id, new_status, actor_name, actor_role, remarks or f"Status transitioned to {new_status}", proof_filename, now_str))

    conn.commit()
    conn.close()

    flash(f"Complaint {complaint_id} updated to '{new_status}'.", "success")
    return redirect(url_for('department.complaint_detail', complaint_id=complaint_id))

@department_bp.route('/complaint/<complaint_id>/simulate-time', methods=['POST'])
def simulate_time(complaint_id):
    """Simulate +1 Day to demonstrate live reminder and escalation triggers."""
    days = int(request.form.get('days', 1))
    events = EscalationService.simulate_advance_time(complaint_id, days)

    if events:
        flash(f"Advanced clock by {days} day(s). Triggered {len(events)} event(s): {', '.join([e['type'] for e in events])}", "warning")
    else:
        flash(f"Advanced clock by {days} day(s). No new escalation threshold crossed yet.", "info")

    return redirect(url_for('department.complaint_detail', complaint_id=complaint_id))

@department_bp.route('/complaint/<complaint_id>/reset-time', methods=['POST'])
def reset_time(complaint_id):
    """Reset simulated time and escalations for demo reset."""
    EscalationService.reset_simulated_time(complaint_id)
    flash(f"Simulated time and escalations reset for {complaint_id}.", "info")
    return redirect(url_for('department.complaint_detail', complaint_id=complaint_id))
