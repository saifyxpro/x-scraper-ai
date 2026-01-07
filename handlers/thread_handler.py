"""
Thread scrape handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_thread
from scrapers.base import check_session
from config import SESSION_PATH

logger = logging.getLogger(__name__)


def do_scrape_thread(url: str, headless: bool, progress=gr.Progress()) -> Tuple[str, str, str]:
    """Handle thread scraping."""
    if not url.strip():
        return "Please enter a tweet URL", "", ""
    
    if not check_session(SESSION_PATH):
        return "No session found. Please login first.", "", ""
    
    try:
        progress(0.2, desc="Loading thread...")
        tweets = asyncio.run(scrape_thread(url.strip(), headless=headless))
        progress(0.8, desc=f"Found {len(tweets)} tweets in thread...")
        
        if not tweets:
            return "Thread not found", "", ""
        
        results = [f"## Thread: {len(tweets)} tweets\n"]
        for i, tweet in enumerate(tweets, 1):
            results.append(f"### {i}. @{tweet.author_username}\n{tweet.text[:200]}...\n---")
        
        progress(1, desc="Done!")
        return "\n".join(results), json.dumps([t.to_dict() for t in tweets], indent=2), ""
    except Exception as e:
        logger.exception("Thread scrape failed")
        return f"Error: {e}", "", ""
