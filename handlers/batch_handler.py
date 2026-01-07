"""
Batch scrape handler.
"""
import asyncio
import json
import logging
from typing import Tuple

import gradio as gr

from scrapers import scrape_tweet, scrape_profile
from scrapers.base import check_session
from config import SESSION_PATH

logger = logging.getLogger(__name__)


def do_batch_scrape(urls_text: str, scrape_type: str, headless: bool, progress=gr.Progress()) -> Tuple[str, str, str]:
    """Handle batch scraping."""
    if not urls_text.strip():
        return "Please enter URLs (one per line)", "", ""
    
    if not check_session(SESSION_PATH):
        return "No session found. Please login first.", "", ""
    
    urls = [u.strip() for u in urls_text.strip().split("\n") if u.strip()]
    if not urls:
        return "No valid URLs found", "", ""
    
    try:
        results_list = []
        all_data = []
        
        for i, url in enumerate(urls):
            progress((i + 1) / len(urls), desc=f"Processing {i + 1}/{len(urls)}...")
            
            try:
                if scrape_type == "tweets":
                    item = asyncio.run(scrape_tweet(url, headless=headless))
                else:
                    item = asyncio.run(scrape_profile(url, headless=headless))
                
                if item:
                    results_list.append(f"✓ {url}")
                    all_data.append(item.to_dict())
                else:
                    results_list.append(f"✗ {url} (not found)")
            except Exception as e:
                results_list.append(f"✗ {url} ({e})")
        
        progress(1, desc="Done!")
        return "\n".join(results_list), json.dumps(all_data, indent=2), ""
    except Exception as e:
        logger.exception("Batch scrape failed")
        return f"Error: {e}", "", ""
