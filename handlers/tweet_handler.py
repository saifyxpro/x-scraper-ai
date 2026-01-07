"""
Tweet scrape handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_tweet
from scrapers.base import check_session
from config import SESSION_PATH
from ui.renderer import render_tweet_html, render_placeholder

logger = logging.getLogger(__name__)


def do_scrape_tweet(url: str, headless: bool, progress=gr.Progress()) -> Tuple[str, str]:
    """Handle tweet scraping."""
    if not url.strip():
        return render_placeholder("Please enter a tweet URL"), ""
    
    if not check_session(SESSION_PATH):
        return render_placeholder("No session found. Please login first."), ""
    
    try:
        progress(0.2, desc="Initializing...")
        tweet = asyncio.run(scrape_tweet(url.strip(), headless=headless))
        progress(0.9, desc="Processing...")
        
        if not tweet:
            return render_placeholder("Tweet not found or unavailable"), ""
        
        html_result = render_tweet_html(tweet)
        
        progress(1, desc="Done!")
        return html_result, json.dumps(tweet.to_dict(), indent=2)
    except Exception as e:
        logger.exception("Tweet scrape failed")
        return render_placeholder(f"Error: {e}"), ""
