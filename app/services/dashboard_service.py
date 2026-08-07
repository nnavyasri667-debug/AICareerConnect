"""
app/services/dashboard_service.py — Dashboard Analytics
==========================================================
Aggregates data from the database to power the dynamic
dashboard widgets, charts, and statistics.
"""

import logging
from datetime import datetime, timedelta, timezone
from sqlalchemy import func

from app.extensions import db
from app.models.user import User
from app.models.conversation import Conversation
from app.models.career import CareerProfile, Skill

logger = logging.getLogger(__name__)


class DashboardService:
    """Service layer for dashboard data aggregation."""

    @staticmethod
    def get_user_stats(user_id):
        """
        Get summary statistics for the dashboard header cards.

        Returns dict with:
            - total_conversations: Total chat messages
            - total_sessions: Unique chat sessions
            - career_profiles: Number of career profiles
            - total_skills: Number of tracked skills
            - tokens_used: Total AI tokens consumed
        """
        total_conversations = Conversation.query.filter_by(
            user_id=user_id
        ).count()

        total_sessions = db.session.query(
            func.count(func.distinct(Conversation.session_id))
        ).filter(Conversation.user_id == user_id).scalar() or 0

        career_profiles = CareerProfile.query.filter_by(
            user_id=user_id
        ).count()

        total_skills = db.session.query(
            func.count(func.distinct(Skill.id))
        ).join(CareerProfile.skills).filter(
            CareerProfile.user_id == user_id
        ).scalar() or 0

        tokens_used = db.session.query(
            func.sum(Conversation.tokens_used)
        ).filter(Conversation.user_id == user_id).scalar() or 0

        return {
            "total_conversations": total_conversations,
            "total_sessions": total_sessions,
            "career_profiles": career_profiles,
            "total_skills": total_skills,
            "tokens_used": tokens_used,
        }

    @staticmethod
    def get_activity_timeline(user_id, days=30):
        """
        Get daily conversation counts for the last N days.
        Used for the activity line/bar chart.

        Returns dict with:
            - labels: List of date strings
            - data: List of message counts per day
        """
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)

        conversations = Conversation.query.filter(
            Conversation.user_id == user_id,
            Conversation.created_at >= start_date,
        ).all()

        # Group by date
        daily_counts = {}
        for conv in conversations:
            date_key = conv.created_at.strftime("%Y-%m-%d")
            daily_counts[date_key] = daily_counts.get(date_key, 0) + 1

        # Fill in missing days with zero
        labels = []
        data = []
        current = start_date
        while current <= end_date:
            date_str = current.strftime("%Y-%m-%d")
            labels.append(date_str)
            data.append(daily_counts.get(date_str, 0))
            current += timedelta(days=1)

        return {"labels": labels, "data": data}

    @staticmethod
    def get_skill_breakdown(user_id):
        """
        Get skill distribution grouped by category.
        Used for radar/pie charts.

        Returns dict with:
            - labels: Skill category names
            - data: Counts per category
            - skills: Detailed skill list
        """
        profiles = CareerProfile.query.filter_by(user_id=user_id).all()

        category_counts = {}
        skill_list = []

        for profile in profiles:
            for skill in profile.skills:
                category = skill.category or "Other"
                category_counts[category] = category_counts.get(category, 0) + 1
                skill_list.append({
                    "name": skill.name,
                    "category": category,
                    "proficiency": skill.proficiency,
                })

        return {
            "labels": list(category_counts.keys()),
            "data": list(category_counts.values()),
            "skills": skill_list,
        }

    @staticmethod
    def get_career_insights(user_id):
        """
        Get career match scores and recommendations summary.
        Used for career insight widgets.

        Returns list of profile summaries.
        """
        profiles = CareerProfile.query.filter_by(user_id=user_id).all()

        insights = []
        for profile in profiles:
            insights.append({
                "title": profile.title,
                "current_role": profile.current_role,
                "match_score": profile.match_score,
                "career_goal": profile.career_goal,
                "skills_count": len(profile.skills),
                "has_recommendation": bool(profile.recommendation),
            })

        return {"profiles": insights}
