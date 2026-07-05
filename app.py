import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

from models import db, Student
from gemini_service import generate_student_summary, GeminiError

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    BASE_DIR, "instance", "edulens.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ---------- Routes ----------

@app.route("/")
def dashboard():
    class_filter = request.args.get("class_name", "").strip()
    query = Student.query
    if class_filter:
        query = query.filter(Student.class_name == class_filter)
    students = query.order_by(Student.class_name, Student.name).all()

    all_classes = sorted({s.class_name for s in Student.query.all()})

    # class-level insights
    total = len(students)
    avg_marks = round(sum(s.marks_percentage for s in students) / total, 1) if total else 0
    avg_attendance = round(sum(s.attendance_percentage for s in students) / total, 1) if total else 0
    at_risk_count = sum(1 for s in students if s.overall_risk_flag()[1] == "risk")
    needs_attention_count = sum(1 for s in students if s.overall_risk_flag()[1] == "warn")

    return render_template(
        "dashboard.html",
        students=students,
        all_classes=all_classes,
        selected_class=class_filter,
        total=total,
        avg_marks=avg_marks,
        avg_attendance=avg_attendance,
        at_risk_count=at_risk_count,
        needs_attention_count=needs_attention_count,
    )


@app.route("/students/new", methods=["GET", "POST"])
def new_student():
    if request.method == "POST":
        try:
            student = Student(
                name=request.form["name"].strip(),
                roll_number=request.form["roll_number"].strip(),
                class_name=request.form["class_name"].strip(),
                section=request.form.get("section", "").strip(),
                marks_percentage=float(request.form.get("marks_percentage") or 0),
                attendance_percentage=float(request.form.get("attendance_percentage") or 0),
                assignment_completion=float(request.form.get("assignment_completion") or 0),
                class_participation=int(request.form.get("class_participation") or 5),
                discipline_score=int(request.form.get("discipline_score") or 5),
                peer_collaboration=int(request.form.get("peer_collaboration") or 5),
                extracurricular_engagement=int(request.form.get("extracurricular_engagement") or 5),
                teacher_remarks=request.form.get("teacher_remarks", "").strip(),
            )
            db.session.add(student)
            db.session.commit()
            flash(f"Student '{student.name}' added successfully.", "success")
            return redirect(url_for("dashboard"))
        except ValueError:
            flash("Please check your numeric fields — something wasn't a valid number.", "error")
        except Exception as e:
            db.session.rollback()
            if "UNIQUE constraint" in str(e):
                flash("A student with that roll number already exists.", "error")
            else:
                flash(f"Something went wrong: {e}", "error")

    return render_template("student_form.html", student=None)


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)

    if request.method == "POST":
        try:
            student.name = request.form["name"].strip()
            student.roll_number = request.form["roll_number"].strip()
            student.class_name = request.form["class_name"].strip()
            student.section = request.form.get("section", "").strip()
            student.marks_percentage = float(request.form.get("marks_percentage") or 0)
            student.attendance_percentage = float(request.form.get("attendance_percentage") or 0)
            student.assignment_completion = float(request.form.get("assignment_completion") or 0)
            student.class_participation = int(request.form.get("class_participation") or 5)
            student.discipline_score = int(request.form.get("discipline_score") or 5)
            student.peer_collaboration = int(request.form.get("peer_collaboration") or 5)
            student.extracurricular_engagement = int(request.form.get("extracurricular_engagement") or 5)
            student.teacher_remarks = request.form.get("teacher_remarks", "").strip()
            # Data changed -> invalidate cached AI summary
            student.ai_summary = None
            student.ai_summary_generated_at = None
            db.session.commit()
            flash(f"Student '{student.name}' updated.", "success")
            return redirect(url_for("student_profile", student_id=student.id))
        except ValueError:
            flash("Please check your numeric fields — something wasn't a valid number.", "error")
        except Exception as e:
            db.session.rollback()
            flash(f"Something went wrong: {e}", "error")

    return render_template("student_form.html", student=student)


@app.route("/students/<int:student_id>")
def student_profile(student_id):
    student = Student.query.get_or_404(student_id)
    risk_label, risk_class = student.overall_risk_flag()
    return render_template(
        "student_profile.html", student=student, risk_label=risk_label, risk_class=risk_class
    )


@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash(f"Student '{student.name}' deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/students/<int:student_id>/generate-summary", methods=["POST"])
def generate_summary(student_id):
    student = Student.query.get_or_404(student_id)
    try:
        summary = generate_student_summary(student)
        student.ai_summary = summary
        student.ai_summary_generated_at = datetime.utcnow()
        db.session.commit()
        return jsonify({"ok": True, "summary": summary})
    except GeminiError as e:
        return jsonify({"ok": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Unexpected error: {e}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
