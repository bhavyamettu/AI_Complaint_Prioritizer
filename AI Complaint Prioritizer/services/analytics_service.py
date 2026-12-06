from database.db import get_db_connection
from config import Config

class AnalyticsService:
    """
    Analytics & Aggregation Service for Community & Department Dashboards.
    """

    @classmethod
    def get_summary_metrics(cls, department_id=None):
        conn = get_db_connection()
        cur = conn.cursor()

        dept_filter = "WHERE department_id = ?" if department_id else ""
        params = (department_id,) if department_id else ()

        # Total
        cur.execute(f"SELECT COUNT(*) as total FROM complaints {dept_filter}", params)
        total = cur.fetchone()['total']

        # By Priority
        cur.execute(f"""
            SELECT 
                SUM(CASE WHEN priority = 'Critical' THEN 1 ELSE 0 END) as critical,
                SUM(CASE WHEN priority = 'High' THEN 1 ELSE 0 END) as high,
                SUM(CASE WHEN priority = 'Medium' THEN 1 ELSE 0 END) as medium,
                SUM(CASE WHEN priority = 'Low' THEN 1 ELSE 0 END) as low,
                SUM(CASE WHEN is_escalated = 1 AND status NOT IN ('Resolved', 'Citizen Confirmed') THEN 1 ELSE 0 END) as escalated,
                SUM(CASE WHEN status IN ('Resolved', 'Citizen Confirmed') THEN 1 ELSE 0 END) as resolved,
                SUM(CASE WHEN status IN ('Submitted', 'AI Analyzed', 'Department Assigned') THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status IN ('Accepted', 'In Progress') THEN 1 ELSE 0 END) as in_progress
            FROM complaints {dept_filter}
        """, params)
        counts = dict(cur.fetchone())

        # Category Breakdown
        cur.execute(f"""
            SELECT category, COUNT(*) as count
            FROM complaints {dept_filter}
            GROUP BY category
            ORDER BY count DESC
        """, params)
        category_rows = [dict(row) for row in cur.fetchall()]

        # Ward Breakdown
        cur.execute(f"""
            SELECT ward, COUNT(*) as count
            FROM complaints {dept_filter}
            GROUP BY ward
            ORDER BY count DESC
        """, params)
        ward_rows = [dict(row) for row in cur.fetchall()]

        conn.close()

        resolved_count = counts.get('resolved') or 0
        resolution_rate = round((resolved_count / total * 100), 1) if total > 0 else 100.0

        return {
            "total": total,
            "critical": counts.get('critical') or 0,
            "high": counts.get('high') or 0,
            "medium": counts.get('medium') or 0,
            "low": counts.get('low') or 0,
            "escalated": counts.get('escalated') or 0,
            "resolved": resolved_count,
            "pending": counts.get('pending') or 0,
            "in_progress": counts.get('in_progress') or 0,
            "resolution_rate": resolution_rate,
            "category_breakdown": category_rows,
            "ward_breakdown": ward_rows
        }

    @classmethod
    def get_recent_resolved_complaints(cls, limit=6):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.*, d.name as dept_name, d.icon as dept_icon
            FROM complaints c
            JOIN departments d ON c.department_id = d.department_id
            WHERE c.status IN ('Resolved', 'Citizen Confirmed')
            ORDER BY c.resolved_at DESC, c.updated_at DESC
            LIMIT ?
        """, (limit,))
        rows = [dict(row) for row in cur.fetchall()]
        conn.close()
        return rows

    @classmethod
    def get_department_leaderboard(cls):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                d.department_id,
                d.name,
                d.icon,
                d.officer_name,
                COUNT(c.complaint_id) as total_received,
                SUM(CASE WHEN c.status IN ('Resolved', 'Citizen Confirmed') THEN 1 ELSE 0 END) as resolved_count,
                SUM(CASE WHEN c.is_escalated = 1 AND c.status NOT IN ('Resolved', 'Citizen Confirmed') THEN 1 ELSE 0 END) as escalated_count,
                SUM(CASE WHEN c.priority = 'Critical' AND c.status NOT IN ('Resolved', 'Citizen Confirmed') THEN 1 ELSE 0 END) as active_critical
            FROM departments d
            LEFT JOIN complaints c ON d.department_id = c.department_id
            GROUP BY d.department_id
            ORDER BY total_received DESC
        """)
        rows = [dict(row) for row in cur.fetchall()]
        conn.close()
        for r in rows:
            tot = r['total_received'] or 0
            res = r['resolved_count'] or 0
            r['rate'] = round((res / tot * 100), 1) if tot > 0 else 100.0
        return rows
