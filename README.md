# 📚 Student Assignment & Deadline Tracker

A complete, professional Flask + SQLite web application to help students organize assignments,
track deadlines, and monitor academic progress through a modern dashboard.

---

## ✨ Features

- **Dashboard** – Stats cards (total, pending, completed, overdue, due today, completion %)
- **Add / Edit Assignments** – Title, subject, description, assigned date, due date, priority, status
- **Deadline Tracking** – Automatic urgency color coding (overdue 🔴, today 🟠, soon 🟡, normal 🟢)
- **Search & Filter** – Search by title/subject, filter by status, priority, subject
- **Subject Management** – Add subjects with custom color tags, view assignment counts
- **Progress Tracking** – Live completion percentage with progress bar
- **Notifications** – Flash warnings for overdue and due-today assignments

---

## 🚀 Installation & Running

### Prerequisites
- Python 3.8 or higher  
- pip

### Windows Setup

```powershell
# 1. Navigate to the project folder
cd student_tracker

# 2. Create a virtual environment
python -m venv venv

# 3. Activate the virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python app.py
```

### Then open your browser
```
http://localhost:5000
```

---

## 📁 Project Structure

```
student_tracker/
├── app.py              ← Flask routes & application logic
├── database.py         ← SQLite database setup and all CRUD operations
├── requirements.txt    ← Python dependencies (Flask only)
├── tracker.db          ← SQLite database (auto-created on first run)
├── templates/
│   ├── base.html           ← Shared layout (sidebar, header, flash messages)
│   ├── index.html          ← Dashboard page
│   ├── assignments.html    ← Assignment list with search & filters
│   ├── add_assignment.html ← Add new assignment form
│   ├── edit_assignment.html← Edit existing assignment form
│   └── subjects.html       ← Subject management page
└── static/
    └── css/
        └── style.css       ← All application styles
```

---

## 🎓 Default Subjects

The app seeds 5 default subjects on first run:
- Mathematics (red)
- Science (green)  
- English (blue)
- History (amber)
- Computer Science (purple)

You can add, delete, and customize subjects from the **Subjects** page.

---

## 🛠️ Tech Stack

| Layer    | Technology |
|----------|-----------|
| Backend  | Python Flask |
| Database | SQLite (via Python `sqlite3`) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Templating | Jinja2 |
