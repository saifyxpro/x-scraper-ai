"""
UI components for Twitter Gradio Scraper.
"""
from .styles import SHARED_CSS
from .icons import VERIFIED_BADGE_SVG, REPLY_ICON, RETWEET_ICON, LIKE_ICON, VIEWS_ICON
from .renderer import render_tweet_html, render_profile_html, render_replies_html, render_placeholder

__all__ = [
    "SHARED_CSS",
    "VERIFIED_BADGE_SVG", "REPLY_ICON", "RETWEET_ICON", "LIKE_ICON", "VIEWS_ICON",
    "render_tweet_html", "render_profile_html", "render_replies_html", "render_placeholder",
]
