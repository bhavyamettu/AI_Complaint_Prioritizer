-- AI Complaint Prioritizer Relational Schema

CREATE TABLE IF NOT EXISTS departments (
    department_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    icon TEXT,
    officer_name TEXT NOT NULL,
    officer_role TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT,
    address TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS complaints (
    complaint_id TEXT PRIMARY KEY,
    user_id INTEGER,
    citizen_name TEXT NOT NULL,
    citizen_phone TEXT NOT NULL,
    citizen_email TEXT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    voice_file TEXT,
    voice_transcript TEXT,
    photo_file TEXT,
    latitude REAL,
    longitude REAL,
    address TEXT NOT NULL,
    ward TEXT DEFAULT 'Central Ward',
    category TEXT NOT NULL,
    department_id TEXT NOT NULL,
    priority TEXT NOT NULL CHECK(priority IN ('Critical', 'High', 'Medium', 'Low')),
    ai_confidence REAL DEFAULT 0.95,
    ai_reasoning TEXT,
    ai_factors TEXT,
    status TEXT NOT NULL DEFAULT 'Submitted' CHECK(status IN ('Submitted', 'AI Analyzed', 'Department Assigned', 'Accepted', 'In Progress', 'Resolved', 'Citizen Confirmed')),
    assigned_worker TEXT,
    resolution_proof TEXT,
    resolution_notes TEXT,
    sla_hours INTEGER DEFAULT 48,
    sla_due_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    is_escalated INTEGER DEFAULT 0,
    escalation_level INTEGER DEFAULT 0,
    escalation_target TEXT,
    reminder_count INTEGER DEFAULT 0,
    last_reminder_at DATETIME,
    simulated_days_offset INTEGER DEFAULT 0,
    FOREIGN KEY(department_id) REFERENCES departments(department_id),
    FOREIGN KEY(user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS reminders (
    reminder_id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id TEXT NOT NULL,
    reminder_number INTEGER NOT NULL,
    recipient_name TEXT NOT NULL,
    recipient_role TEXT NOT NULL,
    message TEXT NOT NULL,
    sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    escalation_level INTEGER DEFAULT 0,
    status TEXT DEFAULT 'Delivered',
    FOREIGN KEY(complaint_id) REFERENCES complaints(complaint_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS updates (
    update_id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id TEXT NOT NULL,
    status TEXT NOT NULL,
    actor_name TEXT NOT NULL,
    actor_role TEXT NOT NULL,
    remarks TEXT,
    proof_photo TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(complaint_id) REFERENCES complaints(complaint_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS duplicate_clusters (
    cluster_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    ward TEXT NOT NULL,
    landmark TEXT,
    complaint_count INTEGER DEFAULT 1,
    primary_complaint_id TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_complaints_dept ON complaints(department_id);
CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status);
CREATE INDEX IF NOT EXISTS idx_complaints_priority ON complaints(priority);
CREATE INDEX IF NOT EXISTS idx_complaints_created ON complaints(created_at);
CREATE INDEX IF NOT EXISTS idx_updates_complaint ON updates(complaint_id);
CREATE INDEX IF NOT EXISTS idx_reminders_complaint ON reminders(complaint_id);
