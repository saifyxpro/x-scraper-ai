"""
Tweet scraper module - scrapes individual tweets.
"""
import asyncio
import logging
from typing import Optional

from playwright.async_api import Response

from .base import AuthenticatedScraper, Tweet, DEFAULT_SESSION_PATH

logger = logging.getLogger(__name__)


async def scrape_tweet(url: str, headless: bool = True) -> Optional[Tweet]:
    """Scrape a single tweet by URL."""
    async with AuthenticatedScraper(DEFAULT_SESSION_PATH, headless=headless) as scraper:
        tweet_id = scraper.extract_tweet_id(url)
        captured_data = []
        
        async def handle_response(response: Response):
            resp_url = response.url
            if "/graphql/" in resp_url and response.status == 200:
                try:
                    data = await response.json()
                    captured_data.append(data)
                except:
                    pass
        
        scraper.page.on("response", handle_response)
        
        try:
            await scraper.page.goto(url, wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            try:
                await scraper.page.wait_for_selector('[data-testid="tweet"]', timeout=10000)
            except:
                pass
            
            await asyncio.sleep(2)
        finally:
            scraper.page.remove_listener("response", handle_response)
        
        # Parse captured responses
        for data in captured_data:
            tweet = _parse_tweet_from_detail(scraper, data, tweet_id)
            if tweet:
                return tweet
        
        logger.warning("No tweet found in %d responses", len(captured_data))
        return None


def _parse_tweet_from_detail(scraper: AuthenticatedScraper, data: dict, target_id: str) -> Optional[Tweet]:
    """Parse tweet from TweetDetail response."""
    try:
        # Try direct tweetResult path
        result = data.get("data", {}).get("tweetResult", {}).get("result", {})
        if result:
            tweet = scraper.parse_tweet_result(result)
            if tweet and tweet.id == target_id:
                return tweet
        
        # Try threaded conversation path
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
                    if tweet and tweet.id == target_id:
                        return tweet
    except Exception as e:
        logger.debug("Parse error: %s", e)
    
    return None
