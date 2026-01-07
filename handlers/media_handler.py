"""
Media extraction handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_tweet
from scrapers.base import check_session
from config import SESSION_PATH

logger = logging.getLogger(__name__)


def do_extract_media(url: str, headless: bool, progress=gr.Progress()) -> Tuple[str, str, str]:
    """Handle media extraction."""
    if not url.strip():
        return "Please enter a tweet URL", "", ""
    
    if not check_session(SESSION_PATH):
        return "No session found. Please login first.", "", ""
    
    try:
        progress(0.2, desc="Extracting media...")
        tweet = asyncio.run(scrape_tweet(url.strip(), headless=headless))
        progress(0.8, desc="Processing...")
        
        if not tweet or not tweet.media_urls:
            return "No media found", "", ""
        
        results = [f"## Found {len(tweet.media_urls)} media items\n"]
        for i, media_url in enumerate(tweet.media_urls, 1):
            media_type = "Video" if ".mp4" in media_url else "Image"
            results.append(f"{i}. [{media_type}]({media_url})\n")
        
        progress(1, desc="Done!")
        return "\n".join(results), json.dumps(tweet.media_urls, indent=2), ""
    except Exception as e:
        logger.exception("Media extraction failed")
        return f"Error: {e}", "", ""
