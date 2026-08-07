"""
app/services/career_service.py — Career Logic Service
========================================================
Business logic for career recommendations, skill-gap
analysis, and job matching. Combines database queries
with Mistral AI insights.
"""

import logging
from app.extensions import db
from app.models.career import CareerProfile, Skill
from app.services.mistral_service import MistralService

logger = logging.getLogger(__name__)


class CareerService:
    """Service layer for career-related operations."""

    @staticmethod
    def create_profile(user_id, data):
        """
        Create a new career profile for a user.

        Args:
            user_id: The user's ID.
            data: Dict with profile fields.

        Returns:
            The created CareerProfile instance.
        """
        profile = CareerProfile(
            user_id=user_id,
            title=data.get("title", "Untitled"),
            current_role=data.get("current_role"),
            experience_years=data.get("experience_years", 0),
            education=data.get("education"),
            career_goal=data.get("career_goal"),
        )

        # Link skills
        skill_names = data.get("skills", [])
        for name in skill_names:
            skill = Skill.query.filter_by(name=name).first()
            if not skill:
                skill = Skill(name=name, category="General")
                db.session.add(skill)
            profile.skills.append(skill)

        db.session.add(profile)
        db.session.commit()

        logger.info(f"Created career profile '{profile.title}' for user {user_id}")
        return profile

    @staticmethod
    def get_ai_recommendation(profile):
        """
        Generate AI-powered career recommendations for a profile.

        Args:
            profile: CareerProfile instance.

        Returns:
            AI recommendation text.
        """
        user_data = {
            "current_role": profile.current_role,
            "experience_years": profile.experience_years,
            "skills": [s.name for s in profile.skills],
            "education": profile.education,
            "career_goal": profile.career_goal,
        }

        recommendation = MistralService.analyze_career(user_data)

        # Save recommendation to profile
        profile.recommendation = recommendation
        db.session.commit()

        return recommendation

    @staticmethod
    def calculate_match_score(profile, target_role_skills):
        """
        Calculate a compatibility score between a user's skills
        and the required skills for a target role.

        Args:
            profile: CareerProfile instance.
            target_role_skills: List of required skill names.

        Returns:
            Float score between 0 and 100.
        """
        user_skills = {s.name.lower() for s in profile.skills}
        target_skills = {s.lower() for s in target_role_skills}

        if not target_skills:
            return 0.0

        matching = user_skills & target_skills
        score = (len(matching) / len(target_skills)) * 100

        profile.match_score = round(score, 1)
        db.session.commit()

        return score

    @staticmethod
    def get_user_profiles(user_id):
        """Get all career profiles for a user."""
        return CareerProfile.query.filter_by(user_id=user_id).all()
