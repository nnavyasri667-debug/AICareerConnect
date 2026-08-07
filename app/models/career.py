"""
app/models/career.py — Career & Skill Models
================================================
Stores career profiles, skills, and the many-to-many
relationship between them for skill-gap analysis.
"""

from datetime import datetime, timezone
from app.extensions import db


# Association table for many-to-many: CareerProfile <-> Skill
career_skills = db.Table(
    "career_skills",
    db.Column("career_id", db.Integer, db.ForeignKey("career_profiles.id"), primary_key=True),
    db.Column("skill_id", db.Integer, db.ForeignKey("skills.id"), primary_key=True),
)


class CareerProfile(db.Model):
    """A user's career profile with goals and current status."""

    __tablename__ = "career_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)  # e.g. "Data Scientist"
    current_role = db.Column(db.String(150), nullable=True)
    experience_years = db.Column(db.Integer, default=0)
    education = db.Column(db.String(200), nullable=True)
    career_goal = db.Column(db.Text, nullable=True)
    recommendation = db.Column(db.Text, nullable=True)  # AI-generated advice
    match_score = db.Column(db.Float, default=0.0)  # 0–100 compatibility score
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Many-to-many relationship with skills
    skills = db.relationship(
        "Skill", secondary=career_skills, backref=db.backref("careers", lazy="dynamic")
    )

    def __repr__(self):
        return f"<CareerProfile {self.title} (User {self.user_id})>"


class Skill(db.Model):
    """Individual skill that can be linked to career profiles."""

    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=True)  # e.g. "Technical", "Soft"
    proficiency = db.Column(db.String(20), default="beginner")  # beginner/intermediate/advanced

    def __repr__(self):
        return f"<Skill {self.name}>"
