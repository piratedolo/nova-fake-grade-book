# Northern Virginia Fake Gradebook (Django)

A 3-page Django website for a school project:

1. **Login page** with role selection and password.
2. **Student gradebook page** showing semesters, courses, credits, semester GPA, and cumulative GPA.
3. **Teacher data-entry page** that controls what appears in the student view.

## Features

- Separate passwords for Student and Teacher views.
- Teacher can add/update:
  - Student name and ID
  - Unlimited semesters
  - Unlimited courses per semester
- Courses selected from a Northern Virginia-style course list.
- Automatic semester GPA and cumulative GPA calculations.

## Quick start (local)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Environment variables

Set these for production (PythonAnywhere):

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS=yourusername.pythonanywhere.com`
- `STUDENT_ACCESS_PASSWORD=your-student-password`
- `TEACHER_ACCESS_PASSWORD=your-teacher-password`

## PythonAnywhere deployment notes

1. Create a new **Web app** on PythonAnywhere (manual config, Python 3.10+).
2. Clone/upload this project.
3. Create a virtualenv and install requirements.
4. In WSGI config, point to `novagradebook.wsgi`.
5. Run migrations in a Bash console:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```
6. Set environment variables in the Web app settings (or WSGI file).
7. Reload the web app.

## Security note

This project uses simple role passwords for demo/school use. For real systems, use full Django authentication with per-user accounts and hashed passwords.
