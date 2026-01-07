"""
Profile scrape handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_profile
from scrapers.base import check_session
from config import SESSION_PATH
from ui.renderer import render_profile_html, render_placeholder

logger = logging.getLogger(__name__)


def do_scrape_profile(username: str, headless: bool, progress=gr.Progress()) -> Tuple[str, str]:
    """Handle profile scraping."""
    if not username.strip():
        return render_placeholder("Please enter a username"), ""
    
    if not check_session(SESSION_PATH):
        return render_placeholder("No session found. Please login first."), ""
    
    try:
        progress(0.2, desc="Fetching profile...")
        profile = asyncio.run(scrape_profile(username.strip(), headless=headless))
        progress(0.9, desc="Processing...")
        
        if not profile:
            return render_placeholder("Profile not found"), ""
        
        html_result = render_profile_html(profile)
        
        progress(1, desc="Done!")
        return html_result, json.dumps(profile.to_dict(), indent=2)
    except Exception as e:
        logger.exception("Profile scrape failed")
        return render_placeholder(f"Error: {e}"), ""
