from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    class_name = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Objective / academic parameters
    marks_percentage = db.Column(db.Float, default=0.0)       # overall %
    attendance_percentage = db.Column(db.Float, default=0.0)  # overall %
    assignment_completion = db.Column(db.Float, default=0.0)  # % of assignments submitted on time

    # Subjective / behavioral parameters (rated 1-10 by teacher)
    class_participation = db.Column(db.Integer, default=5)
    discipline_score = db.Column(db.Integer, default=5)
    peer_collaboration = db.Column(db.Integer, default=5)
    extracurricular_engagement = db.Column(db.Integer, default=5)

    # Free-text teacher remarks (qualitative, non-objective input)
    teacher_remarks = db.Column(db.Text)

    # Cached AI-generated summary
    ai_summary = db.Column(db.Text)
    ai_summary_generated_at = db.Column(db.DateTime)

    def overall_risk_flag(self):
        """Very simple rule-based flag, used alongside the AI summary."""
        score = (
            self.marks_percentage * 0.3
            + self.attendance_percentage * 0.2
            + self.assignment_completion * 0.15
            + (self.class_participation * 10) * 0.1
            + (self.discipline_score * 10) * 0.1
            + (self.peer_collaboration * 10) * 0.075
            + (self.extracurricular_engagement * 10) * 0.075
        )
        if score >= 75:
            return ("Good Standing", "good")
        elif score >= 55:
            return ("Needs Attention", "warn")
        else:
            return ("At Risk", "risk")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "roll_number": self.roll_number,
            "class_name": self.class_name,
            "section": self.section,
            "marks_percentage": self.marks_percentage,
            "attendance_percentage": self.attendance_percentage,
            "assignment_completion": self.assignment_completion,
            "class_participation": self.class_participation,
            "discipline_score": self.discipline_score,
            "peer_collaboration": self.peer_collaboration,
            "extracurricular_engagement": self.extracurricular_engagement,
            "teacher_remarks": self.teacher_remarks,
            "ai_summary": self.ai_summary,
        }
