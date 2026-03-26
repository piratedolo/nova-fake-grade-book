from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

STUDENT_PASSWORD = os.getenv("STUDENT_PASSWORD", "student123")
TEACHER_PASSWORD = os.getenv("TEACHER_PASSWORD", "teacher123")
DATA_PATH = Path("data/gradebook.json")

GRADE_POINTS = {
    "A": 4.0,
    "A-": 3.7,
    "B+": 3.3,
    "B": 3.0,
    "B-": 2.7,
    "C+": 2.3,
    "C": 2.0,
    "C-": 1.7,
    "D+": 1.3,
    "D": 1.0,
    "F": 0.0,
}

NOVA_COURSE_CATALOG = [
    "ENG 111 - College Composition I",
    "ENG 112 - College Composition II",
    "MTH 161 - Precalculus I",
    "MTH 167 - Precalculus with Trigonometry",
    "MTH 263 - Calculus I",
    "ITN 101 - Introduction to Network Concepts",
    "ITP 120 - Java Programming I",
    "ITP 150 - Python Programming",
    "CSC 201 - Computer Science I",
    "SDV 100 - College Success Skills",
    "HIS 101 - History of Civilization I",
    "BIO 101 - General Biology I",
]


@dataclass
class Course:
    name: str
    credits: float
    grade: str

    @property
    def quality_points(self) -> float:
        return GRADE_POINTS.get(self.grade, 0.0) * self.credits



def default_data() -> dict[str, Any]:
    return {
        "student": {
            "name": "Alex Johnson",
            "student_id": "NOVA-2026-0021",
        },
        "semesters": [
            {
                "name": "Fall 2025",
                "courses": [
                    {"name": "ENG 111 - College Composition I", "credits": 3.0, "grade": "A"},
                    {"name": "MTH 161 - Precalculus I", "credits": 3.0, "grade": "B+"},
                ],
            },
            {
                "name": "Spring 2026 (Second Semester)",
                "courses": [
                    {"name": "ITP 150 - Python Programming", "credits": 4.0, "grade": "A-"},
                    {"name": "CSC 201 - Computer Science I", "credits": 4.0, "grade": "B"},
                ],
            },
        ],
    }


def load_data() -> dict[str, Any]:
    if not DATA_PATH.exists():
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        seed = default_data()
        save_data(seed)
        return seed
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict[str, Any]) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def compute_term_stats(semester: dict[str, Any]) -> dict[str, Any]:
    courses = [Course(**course) for course in semester.get("courses", [])]
    total_credits = sum(course.credits for course in courses)
    total_quality_points = sum(course.quality_points for course in courses)
    gpa = (total_quality_points / total_credits) if total_credits else 0.0
    return {
        "total_credits": total_credits,
        "gpa": round(gpa, 2),
    }


def compute_cumulative_stats(semesters: list[dict[str, Any]]) -> dict[str, float]:
    all_courses: list[Course] = []
    for semester in semesters:
        all_courses.extend(Course(**course) for course in semester.get("courses", []))

    total_credits = sum(course.credits for course in all_courses)
    total_quality_points = sum(course.quality_points for course in all_courses)
    cumulative_gpa = (total_quality_points / total_credits) if total_credits else 0.0
    return {
        "total_credits": round(total_credits, 2),
        "gpa": round(cumulative_gpa, 2),
    }


@app.route("/", methods=["GET", "POST"])
def login() -> str:
    if request.method == "POST":
        role = request.form.get("role", "")
        password = request.form.get("password", "")
        if role == "student" and password == STUDENT_PASSWORD:
            session["role"] = "student"
            return redirect(url_for("student_gradebook"))
        if role == "teacher" and password == TEACHER_PASSWORD:
            session["role"] = "teacher"
            return redirect(url_for("teacher_entry"))
        flash("Invalid role/password combination.")
    return render_template("login.html")


@app.route("/gradebook")
def student_gradebook() -> str:
    if session.get("role") != "student":
        flash("Please login with the student password first.")
        return redirect(url_for("login"))

    data = load_data()
    semesters = data.get("semesters", [])
    term_stats = {semester["name"]: compute_term_stats(semester) for semester in semesters}
    cumulative = compute_cumulative_stats(semesters)

    return render_template(
        "student.html",
        student=data.get("student", {}),
        semesters=semesters,
        term_stats=term_stats,
        cumulative=cumulative,
    )


@app.route("/teacher", methods=["GET", "POST"])
def teacher_entry() -> str:
    if session.get("role") != "teacher":
        flash("Please login with the teacher password first.")
        return redirect(url_for("login"))

    data = load_data()

    if request.method == "POST":
        data["student"] = {
            "name": request.form.get("student_name", "").strip() or "Unknown Student",
            "student_id": request.form.get("student_id", "").strip() or "Unknown ID",
        }

        semesters: dict[str, list[dict[str, Any]]] = {}
        semester_names = request.form.getlist("semester_name")
        course_names = request.form.getlist("course_name")
        credits = request.form.getlist("credits")
        grades = request.form.getlist("grade")
        course_semester_idxs = request.form.getlist("course_semester_idx")

        for idx, sem_name in enumerate(semester_names):
            sem_clean = sem_name.strip()
            if sem_clean:
                semesters[str(idx)] = [{"__name__": sem_clean}]

        for cname, credit, grade, sem_idx in zip(course_names, credits, grades, course_semester_idxs):
            cname = cname.strip()
            if sem_idx not in semesters or not cname:
                continue
            try:
                credit_value = float(credit)
            except ValueError:
                credit_value = 0.0
            semesters[sem_idx].append(
                {
                    "name": cname,
                    "credits": credit_value,
                    "grade": grade if grade in GRADE_POINTS else "F",
                }
            )

        ordered_semesters: list[dict[str, Any]] = []
        for semester in semesters.values():
            if not semester:
                continue
            name = semester[0]["__name__"]
            courses = semester[1:]
            ordered_semesters.append({"name": name, "courses": courses})

        data["semesters"] = ordered_semesters
        save_data(data)
        flash("Gradebook updated successfully.")
        return redirect(url_for("teacher_entry"))

    return render_template(
        "teacher.html",
        student=data.get("student", {}),
        semesters=data.get("semesters", []),
        catalog=NOVA_COURSE_CATALOG,
        grade_scale=list(GRADE_POINTS.keys()),
    )


@app.route("/logout")
def logout() -> str:
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
