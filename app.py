from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, date
import database as db

app = Flask(__name__)
app.secret_key = 'student_tracker_secret_2024'

# Initialize database on startup
with app.app_context():
    db.init_db()


def enrich_assignments(assignments):
    """Add computed fields (days_left, urgency) to assignment rows."""
    today = date.today()
    enriched = []
    for a in assignments:
        a = dict(a)
        try:
            due = datetime.strptime(a['due_date'], '%Y-%m-%d').date()
            delta = (due - today).days
            a['days_left'] = delta
            if a['status'] == 'completed':
                a['urgency'] = 'completed'
            elif delta < 0:
                a['urgency'] = 'overdue'
            elif delta == 0:
                a['urgency'] = 'today'
            elif delta <= 3:
                a['urgency'] = 'soon'
            else:
                a['urgency'] = 'normal'
        except Exception:
            a['days_left'] = None
            a['urgency'] = 'normal'
        enriched.append(a)
    return enriched


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────
@app.route('/')
def index():
    stats = db.get_dashboard_stats()
    recent = enrich_assignments(db.get_recent_assignments(6))
    subjects = db.get_all_subjects()
    return render_template('index.html', stats=stats, recent=recent, subjects=subjects)


# ─────────────────────────────────────────────
# Assignments – list / search / filter
# ─────────────────────────────────────────────
@app.route('/assignments')
def assignments():
    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '')
    priority_filter = request.args.get('priority', '')
    subject_filter = request.args.get('subject', '')

    rows = db.get_assignments(search, status_filter, priority_filter, subject_filter)
    rows = enrich_assignments(rows)
    subjects = db.get_all_subjects()

    return render_template('assignments.html',
                           assignments=rows,
                           subjects=subjects,
                           search=search,
                           status_filter=status_filter,
                           priority_filter=priority_filter,
                           subject_filter=subject_filter)


# ─────────────────────────────────────────────
# Add Assignment
# ─────────────────────────────────────────────
@app.route('/assignments/add', methods=['GET', 'POST'])
def add_assignment():
    subjects = db.get_all_subjects()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        subject_id = request.form.get('subject_id', '')
        description = request.form.get('description', '').strip()
        assigned_date = request.form.get('assigned_date', '')
        due_date = request.form.get('due_date', '')
        priority = request.form.get('priority', 'medium')
        status = request.form.get('status', 'pending')

        errors = []
        if not title:
            errors.append('Title is required.')
        if not subject_id:
            errors.append('Subject is required.')
        if not assigned_date:
            errors.append('Assigned date is required.')
        if not due_date:
            errors.append('Due date is required.')
        if assigned_date and due_date and due_date < assigned_date:
            errors.append('Due date cannot be before assigned date.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('add_assignment.html', subjects=subjects,
                                   form=request.form)

        db.add_assignment({
            'title': title, 'subject_id': subject_id,
            'description': description, 'assigned_date': assigned_date,
            'due_date': due_date, 'priority': priority, 'status': status
        })
        flash('Assignment added successfully!', 'success')
        return redirect(url_for('assignments'))

    today = date.today().isoformat()
    return render_template('add_assignment.html', subjects=subjects, form={}, today=today)


# ─────────────────────────────────────────────
# Edit Assignment
# ─────────────────────────────────────────────
@app.route('/assignments/edit/<int:assignment_id>', methods=['GET', 'POST'])
def edit_assignment(assignment_id):
    assignment = db.get_assignment(assignment_id)
    if not assignment:
        flash('Assignment not found.', 'error')
        return redirect(url_for('assignments'))

    subjects = db.get_all_subjects()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        subject_id = request.form.get('subject_id', '')
        description = request.form.get('description', '').strip()
        assigned_date = request.form.get('assigned_date', '')
        due_date = request.form.get('due_date', '')
        priority = request.form.get('priority', 'medium')
        status = request.form.get('status', 'pending')

        errors = []
        if not title:
            errors.append('Title is required.')
        if not subject_id:
            errors.append('Subject is required.')
        if not assigned_date:
            errors.append('Assigned date is required.')
        if not due_date:
            errors.append('Due date is required.')
        if assigned_date and due_date and due_date < assigned_date:
            errors.append('Due date cannot be before assigned date.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('edit_assignment.html', subjects=subjects,
                                   assignment=dict(assignment), form=request.form)

        db.update_assignment(assignment_id, {
            'title': title, 'subject_id': subject_id,
            'description': description, 'assigned_date': assigned_date,
            'due_date': due_date, 'priority': priority, 'status': status
        })
        flash('Assignment updated successfully!', 'success')
        return redirect(url_for('assignments'))

    return render_template('edit_assignment.html', subjects=subjects,
                           assignment=dict(assignment), form=dict(assignment))


# ─────────────────────────────────────────────
# Delete Assignment
# ─────────────────────────────────────────────
@app.route('/assignments/delete/<int:assignment_id>', methods=['POST'])
def delete_assignment(assignment_id):
    db.delete_assignment(assignment_id)
    flash('Assignment deleted.', 'success')
    return redirect(url_for('assignments'))


# ─────────────────────────────────────────────
# Mark Complete (AJAX-friendly)
# ─────────────────────────────────────────────
@app.route('/assignments/complete/<int:assignment_id>', methods=['POST'])
def complete_assignment(assignment_id):
    db.mark_complete(assignment_id)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok'})
    flash('Assignment marked as completed!', 'success')
    return redirect(request.referrer or url_for('assignments'))


# ─────────────────────────────────────────────
# Subject Management
# ─────────────────────────────────────────────
@app.route('/subjects')
def subjects():
    all_subjects = db.get_all_subjects()
    conn = db.get_db()
    subject_counts = {}
    for s in all_subjects:
        count = conn.execute(
            "SELECT COUNT(*) FROM assignments WHERE subject_id=?", (s['id'],)
        ).fetchone()[0]
        subject_counts[s['id']] = count
    conn.close()
    return render_template('subjects.html', subjects=all_subjects, counts=subject_counts)


@app.route('/subjects/add', methods=['POST'])
def add_subject():
    name = request.form.get('name', '').strip()
    color = request.form.get('color', '#4f46e5')
    if not name:
        flash('Subject name is required.', 'error')
    else:
        ok, msg = db.add_subject(name, color)
        flash(msg, 'success' if ok else 'error')
    return redirect(url_for('subjects'))


@app.route('/subjects/delete/<int:subject_id>', methods=['POST'])
def delete_subject(subject_id):
    db.delete_subject(subject_id)
    flash('Subject and its assignments deleted.', 'success')
    return redirect(url_for('subjects'))


# ─────────────────────────────────────────────
# Template context helpers
# ─────────────────────────────────────────────
@app.context_processor
def inject_globals():
    return {'current_year': datetime.now().year, 'today': date.today().isoformat()}


if __name__ == '__main__':
    app.run(debug=True, port=5000)
