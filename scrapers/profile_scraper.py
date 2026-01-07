"""
Profile scraper module - scrapes user profiles.
"""
import asyncio
import logging
from typing import Optional

from playwright.async_api import Response

from .base import AuthenticatedScraper, UserProfile, DEFAULT_SESSION_PATH

logger = logging.getLogger(__name__)


async def scrape_profile(username: str, headless: bool = True) -> Optional[UserProfile]:
    """Scrape a user profile by username."""
    username = username.lstrip("@")
    profile_url = f"https://x.com/{username}"
    
    async with AuthenticatedScraper(DEFAULT_SESSION_PATH, headless=headless) as scraper:
        captured_data = []
        
        async def handle_response(response: Response):
            resp_url = response.url
            if ("/graphql/" in resp_url or "UserBy" in resp_url) and response.status == 200:
                try:
                    data = await response.json()
                    captured_data.append(data)
                except:
                    pass
        
        scraper.page.on("response", handle_response)
        
        try:
            await scraper.page.goto(profile_url, wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(3)
            
            try:
                await scraper.page.wait_for_selector('[data-testid="UserName"]', timeout=10000)
            except:
                pass
            
            await asyncio.sleep(2)
        finally:
            scraper.page.remove_listener("response", handle_response)
        
        # Parse captured responses
        for data in captured_data:
            profile = scraper.parse_profile_result(data)
            if profile:
                return profile
        
        logger.warning("No profile found in %d responses", len(captured_data))
        return None
