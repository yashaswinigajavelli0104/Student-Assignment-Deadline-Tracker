import sqlite3
import os
from datetime import datetime

DATABASE = os.path.join(os.path.dirname(__file__), 'tracker.db')


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            color TEXT NOT NULL DEFAULT '#4f46e5',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject_id INTEGER NOT NULL,
            description TEXT,
            assigned_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
        )
    ''')

    # Seed default subjects if empty
    cursor.execute("SELECT COUNT(*) FROM subjects")
    if cursor.fetchone()[0] == 0:
        default_subjects = [
            ('Mathematics', '#ef4444'),
            ('Science', '#10b981'),
            ('English', '#3b82f6'),
            ('History', '#f59e0b'),
            ('Computer Science', '#8b5cf6'),
        ]
        cursor.executemany(
            "INSERT INTO subjects (name, color) VALUES (?, ?)", default_subjects
        )

    conn.commit()
    conn.close()


def get_all_subjects():
    conn = get_db()
    subjects = conn.execute(
        "SELECT * FROM subjects ORDER BY name"
    ).fetchall()
    conn.close()
    return subjects


def add_subject(name, color='#4f46e5'):
    conn = get_db()
    try:
        conn.execute("INSERT INTO subjects (name, color) VALUES (?, ?)", (name, color))
        conn.commit()
        return True, "Subject added successfully."
    except sqlite3.IntegrityError:
        return False, "A subject with that name already exists."
    finally:
        conn.close()


def delete_subject(subject_id):
    conn = get_db()
    conn.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
    conn.commit()
    conn.close()


def add_assignment(data):
    conn = get_db()
    conn.execute('''
        INSERT INTO assignments (title, subject_id, description, assigned_date, due_date, priority, status)
        VALUES (:title, :subject_id, :description, :assigned_date, :due_date, :priority, :status)
    ''', data)
    conn.commit()
    conn.close()


def get_assignment(assignment_id):
    conn = get_db()
    row = conn.execute(
        "SELECT a.*, s.name as subject_name, s.color as subject_color "
        "FROM assignments a JOIN subjects s ON a.subject_id = s.id "
        "WHERE a.id = ?", (assignment_id,)
    ).fetchone()
    conn.close()
    return row


def update_assignment(assignment_id, data):
    data['id'] = assignment_id
    data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db()
    conn.execute('''
        UPDATE assignments
        SET title=:title, subject_id=:subject_id, description=:description,
            assigned_date=:assigned_date, due_date=:due_date,
            priority=:priority, status=:status, updated_at=:updated_at
        WHERE id=:id
    ''', data)
    conn.commit()
    conn.close()


def delete_assignment(assignment_id):
    conn = get_db()
    conn.execute("DELETE FROM assignments WHERE id = ?", (assignment_id,))
    conn.commit()
    conn.close()


def get_assignments(search='', status_filter='', priority_filter='', subject_filter=''):
    conn = get_db()
    query = (
        "SELECT a.*, s.name as subject_name, s.color as subject_color "
        "FROM assignments a JOIN subjects s ON a.subject_id = s.id WHERE 1=1"
    )
    params = []
    if search:
        query += " AND (a.title LIKE ? OR s.name LIKE ?)"
        params += [f'%{search}%', f'%{search}%']
    if status_filter:
        query += " AND a.status = ?"
        params.append(status_filter)
    if priority_filter:
        query += " AND a.priority = ?"
        params.append(priority_filter)
    if subject_filter:
        query += " AND a.subject_id = ?"
        params.append(subject_filter)
    query += " ORDER BY a.due_date ASC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_dashboard_stats():
    conn = get_db()
    today = datetime.now().strftime('%Y-%m-%d')
    stats = {}
    stats['total'] = conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0]
    stats['completed'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status='completed'"
    ).fetchone()[0]
    stats['pending'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status='pending'"
    ).fetchone()[0]
    stats['in_progress'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE status='in_progress'"
    ).fetchone()[0]
    stats['overdue'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE due_date < ? AND status != 'completed'",
        (today,)
    ).fetchone()[0]
    stats['due_today'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE due_date = ? AND status != 'completed'",
        (today,)
    ).fetchone()[0]
    stats['completion_pct'] = (
        round((stats['completed'] / stats['total']) * 100) if stats['total'] > 0 else 0
    )
    # Upcoming 7 days (excluding today)
    stats['upcoming'] = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE due_date > ? AND due_date <= date(?, '+7 days') AND status != 'completed'",
        (today, today)
    ).fetchone()[0]
    conn.close()
    return stats


def get_recent_assignments(limit=5):
    conn = get_db()
    rows = conn.execute(
        "SELECT a.*, s.name as subject_name, s.color as subject_color "
        "FROM assignments a JOIN subjects s ON a.subject_id = s.id "
        "WHERE a.status != 'completed' "
        "ORDER BY a.due_date ASC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return rows


def mark_complete(assignment_id):
    conn = get_db()
    conn.execute(
        "UPDATE assignments SET status='completed', updated_at=? WHERE id=?",
        (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), assignment_id)
    )
    conn.commit()
    conn.close()
