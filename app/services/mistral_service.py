"""
app/services/mistral_service.py — Mistral AI Integration
============================================================
Wraps the Mistral AI REST API for career counseling chat.
Handles authentication, prompt engineering, response parsing,
and error handling.
"""

import os
import logging
from mistralai import Mistral

logger = logging.getLogger(__name__)

# System prompt that establishes the AI's role as a career counselor
SYSTEM_PROMPT = """You are AI Career Connect — an expert AI career counselor and mentor.

Your responsibilities:
1. Provide personalized career guidance based on the user's skills, experience, and goals.
2. Analyze skill gaps and suggest learning paths.
3. Recommend job roles, industries, and career transitions.
4. Help with resume tips, interview preparation, and professional development.
5. Be encouraging, specific, and actionable in your advice.

Always structure your responses clearly with headings and bullet points when appropriate.
Ask follow-up questions to better understand the user's situation.
"""


class MistralService:
    """Static service class for Mistral AI interactions."""

    @staticmethod
    def _get_client():
        """Create and return a Mistral API client."""
        api_key = os.getenv("MISTRAL_API_KEY", "")
        if not api_key:
            raise ValueError(
                "MISTRAL_API_KEY is not set. "
                "Please add it to your .env file."
            )
        return Mistral(api_key=api_key)

    @staticmethod
    def chat(messages, model=None):
        """
        Send a conversation to Mistral AI and get a response.

        Args:
            messages: List of dicts with 'role' and 'content' keys.
            model: Mistral model name (defaults to config value).

        Returns:
            Tuple of (response_text, tokens_used).
        """
        client = MistralService._get_client()
        model = model or os.getenv("MISTRAL_MODEL", "mistral-large-latest")

        # Prepend system prompt
        full_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        full_messages.extend(messages)

        try:
            response = client.chat.complete(
                model=model,
                messages=full_messages,
            )

            content = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0

            logger.info(f"Mistral response: {tokens} tokens used")
            return content, tokens

        except Exception as e:
            logger.error(f"Mistral API error: {str(e)}")
            raise

    @staticmethod
    def analyze_career(user_profile):
        """
        Analyze a user's career profile and generate recommendations.

        Args:
            user_profile: Dict with keys like 'skills', 'experience', 'goals'.

        Returns:
            AI-generated career analysis text.
        """
        prompt = f"""Analyze this career profile and provide detailed recommendations:

**Current Role:** {user_profile.get('current_role', 'Not specified')}
**Experience:** {user_profile.get('experience_years', 0)} years
**Skills:** {', '.join(user_profile.get('skills', []))}
**Education:** {user_profile.get('education', 'Not specified')}
**Career Goal:** {user_profile.get('career_goal', 'Not specified')}

Please provide:
1. Skill gap analysis
2. Recommended learning resources
3. Potential career paths
4. Action items for the next 3-6 months
"""
        messages = [{"role": "user", "content": prompt}]
        response_text, _ = MistralService.chat(messages)
        return response_text
