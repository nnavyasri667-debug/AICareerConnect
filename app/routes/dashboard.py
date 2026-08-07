"""
app/routes/dashboard.py — Dashboard Routes
=============================================
Serves the dynamic dashboard page and exposes JSON API
endpoints for chart data, user stats, and career insights.
"""

from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user

from app.services.dashboard_service import DashboardService

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    """Render the main dashboard page."""
    stats = DashboardService.get_user_stats(current_user.id)
    return render_template("dashboard/index.html", stats=stats)


@dashboard_bp.route("/api/dashboard/stats")
@login_required
def api_stats():
    """JSON API: Return user statistics for dashboard widgets."""
    stats = DashboardService.get_user_stats(current_user.id)
    return jsonify(stats)


@dashboard_bp.route("/api/dashboard/activity")
@login_required
def api_activity():
    """JSON API: Return daily activity data for charts."""
    activity = DashboardService.get_activity_timeline(current_user.id)
    return jsonify(activity)


@dashboard_bp.route("/api/dashboard/skills")
@login_required
def api_skills():
    """JSON API: Return skill distribution data for radar/pie charts."""
    skills = DashboardService.get_skill_breakdown(current_user.id)
    return jsonify(skills)


@dashboard_bp.route("/api/dashboard/career-insights")
@login_required
def api_career_insights():
    """JSON API: Return career match scores and recommendations."""
    insights = DashboardService.get_career_insights(current_user.id)
    return jsonify(insights)
