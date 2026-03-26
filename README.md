# NOVA Fake Gradebook (Flask)

A 3-page Flask website for a school project:

1. **Login page** with separate passwords for student and teacher access.
2. **Student gradebook page** showing semesters, courses, credits, and GPA values.
3. **Teacher entry page** where gradebook data is created/edited and persisted.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open: http://127.0.0.1:5000

## Default passwords

- Student: `student123`
- Teacher: `teacher123`

Use environment variables to override:

- `STUDENT_PASSWORD`
- `TEACHER_PASSWORD`
- `FLASK_SECRET_KEY`

## Deploy online (independent from VS Code localhost)

For simple hosting, deploy to **Render**, **Railway**, or **PythonAnywhere**.

Typical steps:

1. Push this project to GitHub.
2. Create a new web service on your host.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add environment variables for passwords/secret key.

Also add `gunicorn` if you deploy with it.
