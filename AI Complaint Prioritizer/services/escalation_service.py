from datetime import datetime, timedelta
from database.db import get_db_connection, query_db, execute_db
from config import Config
import json

class EscalationService:
    """
    Automated Continuous Reminder & Multi-Tier Escalation Engine.
    Monitors complaint SLAs, dispatches reminders, and escalates delayed issues.
    """

    @classmethod
    def check_and_apply_escalations(cls, complaint_id=None):
        """
        Scans active (unresolved) complaints, computes elapsed simulated/real days,
        and triggers appropriate reminders and multi-tier escalations.
        """
        conn = get_db_connection()
        cur = conn.cursor()

        if complaint_id:
            cur.execute("""
                SELECT c.*, d.name as dept_name, d.officer_name, d.officer_role, d.email as dept_email
                FROM complaints c
                JOIN departments d ON c.department_id = d.department_id
                WHERE c.complaint_id = ? AND c.status NOT IN ('Resolved', 'Citizen Confirmed')
            """, (complaint_id,))
            complaints = cur.fetchall()
        else:
            cur.execute("""
                SELECT c.*, d.name as dept_name, d.officer_name, d.officer_role, d.email as dept_email
                FROM complaints c
                JOIN departments d ON c.department_id = d.department_id
                WHERE c.status NOT IN ('Resolved', 'Citizen Confirmed')
            """)
            complaints = cur.fetchall()

        events_triggered = []

        for c in complaints:
            c_dict = dict(c)
            # Calculate effective elapsed days (real elapsed + simulated days offset)
            created_dt = datetime.strptime(c_dict['created_at'][:19], '%Y-%m-%d %H:%M:%S')
            now_dt = datetime.now()
            real_elapsed_days = (now_dt - created_dt).total_seconds() / 86400.0
            effective_days = real_elapsed_days + (c_dict.get('simulated_days_offset') or 0)

            # Target checks
            reminders_sent = c_dict['reminder_count']
            esc_level = c_dict['escalation_level']

            # Day 2 Reminder (First Notice)
            if effective_days >= 2 and reminders_sent < 1:
                msg = f"🔔 Automated Reminder #1: Complaint {c_dict['complaint_id']} regarding '{c_dict['title']}' has been pending for over 48 hours without resolution."
                cls._add_reminder(cur, c_dict['complaint_id'], 1, c_dict['officer_name'], c_dict['officer_role'], msg, 0)
                cls._add_audit_update(cur, c_dict['complaint_id'], c_dict['status'], "AI Automation System", "System Bot", msg)
                cur.execute("UPDATE complaints SET reminder_count = 1, last_reminder_at = CURRENT_TIMESTAMP WHERE complaint_id = ?", (c_dict['complaint_id'],))
                events_triggered.append({"complaint_id": c_dict['complaint_id'], "type": "Reminder 1", "message": msg})

            # Day 3 Reminder (Second Notice)
            if effective_days >= 3 and reminders_sent < 2:
                msg = f"🔔 Automated Reminder #2 (Urgent): Complaint {c_dict['complaint_id']} SLA is nearing breach. Immediate field action required."
                cls._add_reminder(cur, c_dict['complaint_id'], 2, c_dict['officer_name'], f"Head of {c_dict['dept_name']}", msg, 0)
                cls._add_audit_update(cur, c_dict['complaint_id'], c_dict['status'], "AI Automation System", "System Bot", msg)
                cur.execute("UPDATE complaints SET reminder_count = 2, last_reminder_at = CURRENT_TIMESTAMP WHERE complaint_id = ?", (c_dict['complaint_id'],))
                events_triggered.append({"complaint_id": c_dict['complaint_id'], "type": "Reminder 2", "message": msg})

            # Day 5 Escalation (Level 1: Senior Municipal Officer)
            if effective_days >= 5 and esc_level < 1:
                target_officer = "Dr. Vikramaditya Rao (Senior Zonal Officer)"
                msg = f"⚠️ ESCALATION LEVEL 1: Complaint {c_dict['complaint_id']} has remained unresolved for 5+ days. Escalated to Senior Zonal Authority."
                cls._add_reminder(cur, c_dict['complaint_id'], 3, target_officer, "Senior Zonal Officer", msg, 1)
                cls._add_audit_update(cur, c_dict['complaint_id'], c_dict['status'], "AI Escalation Engine", "System Escalation", msg)
                cur.execute("""
                    UPDATE complaints 
                    SET is_escalated = 1, escalation_level = 1, escalation_target = ?, reminder_count = 3, last_reminder_at = CURRENT_TIMESTAMP 
                    WHERE complaint_id = ?
                """, (target_officer, c_dict['complaint_id']))
                events_triggered.append({"complaint_id": c_dict['complaint_id'], "type": "Escalation Level 1", "message": msg})

            # Day 7 Escalation (Level 2: Municipal Commissioner / Higher Authority)
            if effective_days >= 7 and esc_level < 2:
                target_officer = "Shri Anand Singhal, IAS (Municipal Commissioner)"
                msg = f"🚨 CRITICAL ESCALATION LEVEL 2: Severe Civic Delay (7+ Days). Notified to Municipal Commissioner's Taskforce for immediate intervention."
                cls._add_reminder(cur, c_dict['complaint_id'], 4, target_officer, "Municipal Commissioner", msg, 2)
                cls._add_audit_update(cur, c_dict['complaint_id'], c_dict['status'], "AI Escalation Engine", "System Escalation", msg)
                cur.execute("""
                    UPDATE complaints 
                    SET is_escalated = 1, escalation_level = 2, escalation_target = ?, reminder_count = 4, last_reminder_at = CURRENT_TIMESTAMP 
                    WHERE complaint_id = ?
                """, (target_officer, c_dict['complaint_id']))
                events_triggered.append({"complaint_id": c_dict['complaint_id'], "type": "Escalation Level 2", "message": msg})

        conn.commit()
        conn.close()
        return events_triggered

    @classmethod
    def simulate_advance_time(cls, complaint_id, days_to_add=1):
        """
        Fast-forwards time on a complaint by N days to demonstrate the live
        reminder and escalation triggers in demonstrations.
        """
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE complaints 
            SET simulated_days_offset = COALESCE(simulated_days_offset, 0) + ? 
            WHERE complaint_id = ?
        """, (days_to_add, complaint_id))
        conn.commit()
        conn.close()

        # Run escalation check immediately
        return cls.check_and_apply_escalations(complaint_id)

    @classmethod
    def reset_simulated_time(cls, complaint_id):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE complaints 
            SET simulated_days_offset = 0, is_escalated = 0, escalation_level = 0, reminder_count = 0, escalation_target = NULL 
            WHERE complaint_id = ?
        """, (complaint_id,))
        cur.execute("DELETE FROM reminders WHERE complaint_id = ?", (complaint_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def _add_reminder(cur, complaint_id, reminder_number, recipient_name, recipient_role, message, escalation_level):
        cur.execute("""
            INSERT INTO reminders (complaint_id, reminder_number, recipient_name, recipient_role, message, escalation_level, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Delivered')
        """, (complaint_id, reminder_number, recipient_name, recipient_role, message, escalation_level))

    @staticmethod
    def _add_audit_update(cur, complaint_id, status, actor_name, actor_role, remarks):
        cur.execute("""
            INSERT INTO updates (complaint_id, status, actor_name, actor_role, remarks)
            VALUES (?, ?, ?, ?, ?)
        """, (complaint_id, status, actor_name, actor_role, remarks))
