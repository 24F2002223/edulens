This is still uncompleted version of project and it needs to be improvised
# EduLens — Multi-Parameter Student Profiling System

A simple Flask web app for capturing academic **and** behavioral student
indicators, viewing class-level insights, and generating a plain-language
AI summary + decision guide for each student using Google's Gemini API.

## Tech stack
- Python + Flask
- Flask-SQLAlchemy (SQLite by default — easy to swap for MySQL/Postgres)
- Vanilla HTML/CSS/JS (no frontend framework/build step)
- Gemini API for the AI summary feature

## 1. Setup

```bash
cd edulens
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Add your Gemini API key

Open the `.env` file and paste your key:

```
GEMINI_API_KEY=your_key_here
```

Get a free key at https://aistudio.google.com/apikey — the app works fully
without it (add/edit/view students, dashboard stats), you'll just see a
friendly error if you try to generate an AI summary before adding a key.

## 3. Run the app

```bash
python3 app.py
```

Visit **http://127.0.0.1:5000** in your browser.

The SQLite database is created automatically at `instance/edulens.db` on
first run — no manual migration step needed.

## Features

- **Dashboard**: class-level stats (avg marks, avg attendance, at-risk counts)
  with a filter by class, and a sortable student table.
- **Add / Edit Student**: captures both objective indicators (marks,
  attendance, assignment completion) and subjective/behavioral indicators
  (participation, discipline, collaboration, extracurricular engagement),
  plus free-text teacher remarks.
- **Student Profile**: full breakdown per student, with a rule-based
  "Good Standing / Needs Attention / At Risk" flag.
- **AI Summary & Decision Guide**: click a button to have Gemini read the
  student's full profile and generate a short plain-language summary plus
  actionable next steps for the teacher. Cached in the database until the
  student's data is edited again.

## Project structure

```
edulens/
├── app.py                  # Flask routes
├── models.py                # SQLAlchemy models
├── gemini_service.py         # Gemini API wrapper
├── requirements.txt
├── .env                      # <- paste your API key here
├── instance/                 # SQLite DB lives here (auto-created)
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── student_form.html
│   └── student_profile.html
└── static/
    ├── css/style.css
    └── js/main.js
```

## Notes / next steps you might want

- Swap SQLite for Postgres/MySQL: just change `SQLALCHEMY_DATABASE_URI` in `app.py`.
- Add authentication if multiple teachers will share this deployment.
- The risk flag in `models.py` (`overall_risk_flag`) uses a simple weighted
  formula — tune the weights to match your school's priorities.
=======

