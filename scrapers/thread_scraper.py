"""
Thread scraper module - scrapes tweet threads.
"""
import asyncio
import logging
from typing import Dict, List

from playwright.async_api import Response

from .base import AuthenticatedScraper, Tweet, DEFAULT_SESSION_PATH

logger = logging.getLogger(__name__)


async def scrape_thread(tweet_url: str, headless: bool = True) -> List[Tweet]:
    """Scrape a thread/conversation."""
    async with AuthenticatedScraper(DEFAULT_SESSION_PATH, headless=headless) as scraper:
        username = scraper.extract_username_from_url(tweet_url)
        collected_tweets: Dict[str, Tweet] = {}
        
        async def handle_response(response: Response):
            resp_url = response.url
            if "/graphql/" in resp_url and response.status == 200:
                try:
                    data = await response.json()
                    tweets = _parse_thread(scraper, data, username)
                    for tweet in tweets:
                        if tweet.id not in collected_tweets:
                            collected_tweets[tweet.id] = tweet
                except:
                    pass
        
        scraper.page.on("response", handle_response)
        
        try:
            await scraper.page.goto(tweet_url, wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            # Scroll to load full thread
            for _ in range(10):
                await scraper.page.evaluate("window.scrollBy(0, 800)")
                await asyncio.sleep(1.5)
        finally:
            scraper.page.remove_listener("response", handle_response)
        
        # Sort by tweet ID (chronological)
        sorted_tweets = sorted(
            collected_tweets.values(),
            key=lambda t: int(t.id) if t.id.isdigit() else 0
        )
        return sorted_tweets


def _parse_thread(scraper: AuthenticatedScraper, data: dict, author: str) -> List[Tweet]:
    """Parse thread tweets (same author only)."""
    tweets = []
    try:
        instructions = (
            data.get("data", {})
            .get("threaded_conversation_with_injections_v2", {})
            .get("instructions", [])
        )
        
        for instruction in instructions:
            if instruction.get("type") == "TimelineAddEntries":
                for entry in instruction.get("entries", []):
                    content = entry.get("content", {})
                    item_content = content.get("itemContent", {})
                    tweet_results = item_content.get("tweet_results", {})
                    result = tweet_results.get("result", {})
                    
                    tweet = scraper.parse_tweet_result(result)
                    if tweet and tweet.author_username.lower() == author.lower():
                        tweets.append(tweet)
    except Exception as e:
        logger.debug("Parse error: %s", e)
    
    return tweets
