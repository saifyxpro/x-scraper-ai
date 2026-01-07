"""
Search tweets handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import search_tweets
from scrapers.base import check_session
from config import SESSION_PATH
from ui.renderer import render_search_html, render_placeholder

logger = logging.getLogger(__name__)


def do_search_tweets(query: str, limit: int, headless: bool, progress=gr.Progress()) -> Tuple[str, str]:
    """Handle tweet search."""
    if not query.strip():
        return render_placeholder("Please enter a search query"), ""
    
    if not check_session(SESSION_PATH):
        return render_placeholder("No session found. Please login first."), ""
    
    try:
        progress(0.2, desc="Searching...")
        tweets = asyncio.run(search_tweets(query.strip(), limit=int(limit), headless=headless))
        progress(0.8, desc=f"Found {len(tweets)} tweets...")
        
        if not tweets:
            return render_placeholder("No tweets found"), ""
        
        # Render as HTML cards
        html_result = render_search_html(tweets, query.strip())
        
        progress(1, desc="Done!")
        return html_result, json.dumps([t.to_dict() for t in tweets], indent=2)
    except Exception as e:
        logger.exception("Search failed")
        return render_placeholder(f"Error: {e}"), ""
