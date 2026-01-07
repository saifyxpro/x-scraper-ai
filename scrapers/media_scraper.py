"""
Media scraper module - extracts media from tweets.
"""
import asyncio
import logging
from typing import List, Optional

from .base import MediaItem, DEFAULT_SESSION_PATH
from .tweet_scraper import scrape_tweet

logger = logging.getLogger(__name__)


async def extract_media(tweet_url: str, headless: bool = True) -> List[MediaItem]:
    """Extract media from a tweet."""
    tweet = await scrape_tweet(tweet_url, headless=headless)
    
    if not tweet:
        return []
    
    media_items = []
    for url in tweet.media_urls:
        media_type = "video" if any(x in url for x in [".mp4", "video"]) else "image"
        media_items.append(MediaItem(
            url=url,
            type=media_type,
        ))
    
    return media_items
