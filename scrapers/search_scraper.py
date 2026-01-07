"""
Search scraper module - searches for tweets.
"""
import asyncio
import logging
import urllib.parse
from typing import Dict, List

from playwright.async_api import Response

from .base import AuthenticatedScraper, Tweet, DEFAULT_SESSION_PATH

logger = logging.getLogger(__name__)


async def search_tweets(query: str, limit: int = 20, headless: bool = True) -> List[Tweet]:
    """Search for tweets."""
    encoded_query = urllib.parse.quote(query)
    search_url = f"https://x.com/search?q={encoded_query}&src=typed_query&f=live"
    
    async with AuthenticatedScraper(DEFAULT_SESSION_PATH, headless=headless) as scraper:
        collected_tweets: Dict[str, Tweet] = {}
        
        async def handle_response(response: Response):
            resp_url = response.url
            if ("/graphql/" in resp_url or "SearchTimeline" in resp_url) and response.status == 200:
                try:
                    data = await response.json()
                    tweets = _parse_search_results(scraper, data)
                    for tweet in tweets:
                        if tweet.id not in collected_tweets:
                            collected_tweets[tweet.id] = tweet
                except:
                    pass
        
        scraper.page.on("response", handle_response)
        
        try:
            await scraper.page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            # Scroll to load more
            scroll_count = 0
            while len(collected_tweets) < limit and scroll_count < 20:
                await scraper.page.evaluate("window.scrollBy(0, 1000)")
                await asyncio.sleep(2)
                scroll_count += 1
                logger.debug("Scroll %d: %d tweets", scroll_count, len(collected_tweets))
        finally:
            scraper.page.remove_listener("response", handle_response)
        
        return list(collected_tweets.values())[:limit]


def _parse_search_results(scraper: AuthenticatedScraper, data: dict) -> List[Tweet]:
    """Parse tweets from search results."""
    tweets = []
    try:
        instructions = (
            data.get("data", {})
            .get("search_by_raw_query", {})
            .get("search_timeline", {})
            .get("timeline", {})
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
                    if tweet:
                        tweets.append(tweet)
    except Exception as e:
        logger.debug("Parse error: %s", e)
    
    return tweets
