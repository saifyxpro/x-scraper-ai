"""
Replies scrape handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_replies
from scrapers.base import check_session
from config import SESSION_PATH
from ui.renderer import render_replies_html, render_placeholder

logger = logging.getLogger(__name__)


def do_scrape_replies(url: str, limit: int, headless: bool, progress=gr.Progress()) -> Tuple[str, str]:
    """Handle replies scraping."""
    if not url.strip():
        return render_placeholder("Please enter a tweet URL"), ""
    
    if not check_session(SESSION_PATH):
        return render_placeholder("No session found. Please login first."), ""
    
    try:
        progress(0.2, desc="Loading replies...")
        replies = asyncio.run(scrape_replies(url.strip(), limit=int(limit), headless=headless))
        progress(0.8, desc=f"Found {len(replies)} replies...")
        
        if not replies:
            return render_placeholder("No replies found"), ""
        
        html_result = render_replies_html(replies, tweet_url=url.strip())
        
        progress(1, desc="Done!")
        return html_result, json.dumps([r.to_dict() for r in replies], indent=2)
    except Exception as e:
        logger.exception("Replies scrape failed")
        return render_placeholder(f"Error: {e}"), ""
