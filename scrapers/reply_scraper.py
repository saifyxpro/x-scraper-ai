"""
Reply scraper module - scrapes tweet replies.
"""
import asyncio
import logging
from typing import Dict, List

from playwright.async_api import Response

from .base import AuthenticatedScraper, Tweet, DEFAULT_SESSION_PATH

logger = logging.getLogger(__name__)


async def scrape_replies(tweet_url: str, limit: int = 50, headless: bool = True) -> List[Tweet]:
    """Scrape replies to a tweet."""
    async with AuthenticatedScraper(DEFAULT_SESSION_PATH, headless=headless) as scraper:
        tweet_id = scraper.extract_tweet_id(tweet_url)
        collected_replies: Dict[str, Tweet] = {}
        
        async def handle_response(response: Response):
            resp_url = response.url
            if "/graphql/" in resp_url and response.status == 200:
                try:
                    data = await response.json()
                    replies = _parse_replies(scraper, data, tweet_id)
                    for reply in replies:
                        if reply.id not in collected_replies:
                            collected_replies[reply.id] = reply
                except:
                    pass
        
        scraper.page.on("response", handle_response)
        
        try:
            await scraper.page.goto(tweet_url, wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            # Scroll to load replies
            scroll_count = 0
            while len(collected_replies) < limit and scroll_count < 50:
                await scraper.page.evaluate("window.scrollBy(0, 800)")
                await asyncio.sleep(1.5)
                scroll_count += 1
                
                if scroll_count % 5 == 0:
                    logger.debug("Scroll %d: %d replies", scroll_count, len(collected_replies))
        finally:
            scraper.page.remove_listener("response", handle_response)
        
        # Sort by date
        sorted_replies = sorted(
            collected_replies.values(),
            key=lambda t: t.created_at or t.id,
            reverse=True
        )
        return sorted_replies[:limit]


def _parse_replies(scraper: AuthenticatedScraper, data: dict, root_id: str) -> List[Tweet]:
    """Parse replies from TweetDetail response."""
    replies = []
    try:
        instructions = (
            data.get("data", {})
            .get("threaded_conversation_with_injections_v2", {})
            .get("instructions", [])
        )
        
        for instruction in instructions:
            if instruction.get("type") in ["TimelineAddEntries", "TimelineReplaceEntry"]:
                entries = instruction.get("entries", [])
                if not entries and instruction.get("entry"):
                    entries = [instruction.get("entry")]
                
                for entry in entries:
                    # Parse direct item
                    content = entry.get("content", {})
                    item_content = content.get("itemContent", {})
                    tweet_results = item_content.get("tweet_results", {})
                    result = tweet_results.get("result", {})
                    
                    tweet = scraper.parse_tweet_result(result)
                    if tweet and tweet.id != root_id:
                        replies.append(tweet)
                    
                    # Parse module items (threaded replies)
                    if content.get("entryType") == "TimelineTimelineModule":
                        for item in content.get("items", []):
                            sub_content = item.get("item", {}).get("itemContent", {})
                            sub_results = sub_content.get("tweet_results", {})
                            sub_result = sub_results.get("result", {})
                            
                            sub_tweet = scraper.parse_tweet_result(sub_result)
                            if sub_tweet and sub_tweet.id != root_id:
                                replies.append(sub_tweet)
    except Exception as e:
        logger.debug("Parse error: %s", e)
    
    return replies
