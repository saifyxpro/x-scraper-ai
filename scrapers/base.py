"""
Base module with shared AuthenticatedScraper class and data models.
All scrapers import from here.
"""
from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from playwright.async_api import Page, Response, async_playwright, BrowserContext

logger = logging.getLogger(__name__)

# Default session path
DEFAULT_SESSION_PATH = Path("storage/session.json")


# ==================== DATA MODELS ====================

@dataclass
class Tweet:
    """Represents a scraped tweet."""
    id: str
    text: str
    author_name: str
    author_username: str
    created_at: Optional[datetime] = None
    like_count: int = 0
    retweet_count: int = 0
    reply_count: int = 0
    quote_count: int = 0
    view_count: int = 0
    media_urls: List[str] = field(default_factory=list)
    permalink: str = ""
    is_reply: bool = False
    in_reply_to_id: Optional[str] = None
    conversation_id: Optional[str] = None
    is_verified: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "author_name": self.author_name,
            "author_username": self.author_username,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "like_count": self.like_count,
            "retweet_count": self.retweet_count,
            "reply_count": self.reply_count,
            "quote_count": self.quote_count,
            "view_count": self.view_count,
            "media_urls": self.media_urls,
            "permalink": self.permalink,
            "is_reply": self.is_reply,
            "in_reply_to_id": self.in_reply_to_id,
            "conversation_id": self.conversation_id,
            "is_verified": self.is_verified,
        }


@dataclass
class UserProfile:
    """Represents a Twitter user profile."""
    id: str
    username: str
    name: str
    bio: str = ""
    location: str = ""
    website: str = ""
    followers_count: int = 0
    following_count: int = 0
    tweet_count: int = 0
    likes_count: int = 0
    created_at: Optional[datetime] = None
    profile_image_url: str = ""
    banner_image_url: str = ""
    is_verified: bool = False
    is_blue_verified: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "username": self.username,
            "name": self.name,
            "bio": self.bio,
            "location": self.location,
            "website": self.website,
            "followers_count": self.followers_count,
            "following_count": self.following_count,
            "tweet_count": self.tweet_count,
            "likes_count": self.likes_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "profile_image_url": self.profile_image_url,
            "banner_image_url": self.banner_image_url,
            "is_verified": self.is_verified,
            "is_blue_verified": self.is_blue_verified,
        }


@dataclass
class MediaItem:
    """Represents a media item from a tweet."""
    url: str
    type: str  # "image" or "video"
    width: int = 0
    height: int = 0
    
    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "type": self.type,
            "width": self.width,
            "height": self.height,
        }


# ==================== BASE SCRAPER ====================

class AuthenticatedScraper:
    """
    Base Twitter scraper using authenticated Playwright session.
    All scraper modules inherit from or use this class.
    """
    
    def __init__(
        self,
        session_path: Path = DEFAULT_SESSION_PATH,
        headless: bool = True,
    ):
        self.session_path = session_path
        self.headless = headless
        self._browser = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._playwright = None
    
    async def __aenter__(self):
        await self._init_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._cleanup()
    
    async def _init_browser(self):
        """Initialize browser with session."""
        if not self.session_path.exists():
            raise FileNotFoundError(
                f"Session not found at {self.session_path}. "
                "Click 'Login' button first."
            )
        
        self._playwright = await async_playwright().__aenter__()
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        self._context = await self._browser.new_context(
            storage_state=str(self.session_path),
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        self._page = await self._context.new_page()
    
    async def _cleanup(self):
        """Cleanup browser resources."""
        try:
            if self._browser:
                await self._browser.close()
            if self._playwright:
                await self._playwright.stop()
        except Exception as e:
            logger.debug("Cleanup error: %s", e)
    
    @property
    def page(self) -> Page:
        """Get the current page."""
        return self._page
    
    # ==================== PARSING HELPERS ====================
    
    def parse_tweet_result(self, result: dict) -> Optional[Tweet]:
        """Parse tweet from result object."""
        try:
            # Resolve wrapper types
            current = result
            visited = set()
            while current:
                if id(current) in visited:
                    return None
                visited.add(id(current))
                typename = current.get("__typename")
                if typename == "TweetWithVisibilityResults":
                    current = current.get("result") or current.get("tweet")
                    continue
                if typename == "Tweet":
                    break
                if "tweet" in current:
                    current = current.get("tweet")
                    continue
                if "result" in current:
                    current = current.get("result")
                    continue
                break
            
            if not current or current.get("__typename") != "Tweet":
                return None
            
            legacy = current.get("legacy") or {}
            tweet_id = current.get("rest_id") or legacy.get("id_str")
            
            if not tweet_id:
                return None
            
            # Extract user
            user = self._extract_user_from_tweet(current)
            if not user:
                return None
            
            author_name = user.get("name") or user.get("screen_name") or ""
            author_username = user.get("screen_name") or user.get("username") or ""
            
            if not author_username:
                return None
            
            # Parse timestamp
            created_at = None
            if created_str := legacy.get("created_at"):
                created_at = self._parse_twitter_date(created_str)
            
            # Get metrics
            like_count = legacy.get("favorite_count") or 0
            reply_count = legacy.get("reply_count") or 0
            retweet_count = legacy.get("retweet_count") or 0
            quote_count = legacy.get("quote_count") or 0
            view_count = 0
            try:
                view_count = int(current.get("views", {}).get("count", 0) or 0)
            except:
                pass
            
            # Get media
            media_urls = []
            extended = legacy.get("extended_entities", {}).get("media", [])
            for media in extended:
                if media.get("type") == "video":
                    variants = media.get("video_info", {}).get("variants", [])
                    mp4s = [v for v in variants if v.get("content_type") == "video/mp4"]
                    if mp4s:
                        best = max(mp4s, key=lambda v: v.get("bitrate", 0))
                        url = best.get("url", "").split("?")[0]
                        if url:
                            media_urls.append(url)
                else:
                    url = media.get("media_url_https", "")
                    if url:
                        media_urls.append(url)
            
            # Get full text - check multiple sources for long tweets
            # 1. note_tweet contains expanded text for tweets > 280 chars
            note_tweet = current.get("note_tweet", {})
            note_results = note_tweet.get("note_tweet_results", {})
            note_result = note_results.get("result", {})
            note_text = note_result.get("text", "")
            
            # 2. Check legacy full_text
            legacy_text = legacy.get("full_text") or legacy.get("text") or ""
            
            # Use note_tweet text if available (it has the full content for long tweets)
            text = note_text if note_text else legacy_text
            
            # Extract verified status from user
            is_blue = user.get("is_blue_verified", False)
            is_legacy_verified = user.get("verified", False)
            is_verified = bool(is_blue) or bool(is_legacy_verified)
            
            return Tweet(
                id=tweet_id,
                text=text,
                author_name=author_name,
                author_username=author_username,
                created_at=created_at,
                like_count=like_count,
                retweet_count=retweet_count,
                reply_count=reply_count,
                quote_count=quote_count,
                view_count=view_count,
                media_urls=media_urls,
                permalink=f"https://x.com/{author_username}/status/{tweet_id}",
                is_reply=bool(legacy.get("in_reply_to_status_id_str")),
                in_reply_to_id=legacy.get("in_reply_to_status_id_str"),
                conversation_id=legacy.get("conversation_id_str"),
                is_verified=is_verified,
            )
        except Exception as e:
            logger.debug("Failed to parse tweet: %s", e)
        return None
    
    def _extract_user_from_tweet(self, tweet: dict) -> Optional[dict]:
        """Extract user data from tweet."""
        core = tweet.get("core") or {}
        user_results = core.get("user_results") or core.get("userResults") or {}
        candidate = user_results.get("result")
        
        if isinstance(candidate, dict):
            typename = candidate.get("__typename")
            
            # Extract verified status from multiple fields
            is_blue = candidate.get("is_blue_verified", False)
            has_verified_badge = candidate.get("has_verified_badge", False)
            legacy_verified = candidate.get("legacy", {}).get("verified", False)
            
            # Determine verified status - check multiple fields
            is_verified = bool(is_blue) or bool(has_verified_badge) or bool(legacy_verified)
            
            if typename == "User":
                user_core = candidate.get("core") or {}
                legacy = candidate.get("legacy") or {}
                merged = dict(legacy)
                if user_core.get("name"):
                    merged["name"] = user_core.get("name")
                if user_core.get("screen_name"):
                    merged["screen_name"] = user_core.get("screen_name")
                # Include verified status from parent candidate
                merged["is_blue_verified"] = is_verified
                merged["verified"] = legacy.get("verified", False)
                if merged:
                    return merged
            
            if typename == "UserWithLegacy":
                legacy = candidate.get("legacy") or {}
                if legacy:
                    result = dict(legacy)
                    result["is_blue_verified"] = is_verified
                    return result
            
            if "legacy" in candidate:
                legacy = candidate.get("legacy") or {}
                result = dict(legacy)
                result["is_blue_verified"] = is_verified
                return result
        
        return None
    
    def parse_profile_result(self, data: dict) -> Optional[UserProfile]:
        """Parse profile from response."""
        try:
            # Try multiple paths to find user data
            result = None
            
            # Path 1: data.user.result
            result = data.get("data", {}).get("user", {}).get("result", {})
            
            # Path 2: data.user_result.result (from UserByScreenName)
            if not result or not result.get("legacy"):
                result = data.get("data", {}).get("user_result", {}).get("result", {})
            
            # Path 3: Direct result
            if not result or not result.get("legacy"):
                result = data.get("result", {})
            
            # Path 4: Search for User typename in nested structure
            if not result or not result.get("legacy"):
                result = self._find_user_in_data(data)
            
            if not result or not result.get("legacy"):
                return None
            
            legacy = result.get("legacy", {})
            
            username = legacy.get("screen_name", "")
            name = legacy.get("name", "")
            
            # Fallback to other possible locations for name/username
            if not name:
                name = result.get("name", "") or result.get("core", {}).get("name", "")
            if not username:
                username = result.get("screen_name", "") or result.get("core", {}).get("screen_name", "")
            
            return UserProfile(
                id=result.get("rest_id", "") or result.get("id_str", ""),
                username=username,
                name=name,
                bio=legacy.get("description", ""),
                location=legacy.get("location", ""),
                website=legacy.get("url", ""),
                followers_count=legacy.get("followers_count", 0),
                following_count=legacy.get("friends_count", 0),
                tweet_count=legacy.get("statuses_count", 0),
                likes_count=legacy.get("favourites_count", 0),
                profile_image_url=legacy.get("profile_image_url_https", "").replace("_normal", ""),
                banner_image_url=legacy.get("profile_banner_url", ""),
                is_verified=legacy.get("verified", False),
                is_blue_verified=result.get("is_blue_verified", False),
            )
        except Exception as e:
            logger.debug("Failed to parse profile: %s", e)
        return None
    
    def _find_user_in_data(self, data: dict, depth: int = 0) -> Optional[dict]:
        """Recursively search for User object in data."""
        if depth > 5:  # Limit recursion
            return None
        
        if not isinstance(data, dict):
            return None
        
        # Check if this is a User object
        if data.get("__typename") == "User" and data.get("legacy"):
            return data
        
        # Search nested objects
        for key, value in data.items():
            if isinstance(value, dict):
                result = self._find_user_in_data(value, depth + 1)
                if result:
                    return result
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        result = self._find_user_in_data(item, depth + 1)
                        if result:
                            return result
        
        return None
    
    @staticmethod
    def extract_tweet_id(url: str) -> str:
        """Extract tweet ID from URL."""
        parsed = urlparse(url)
        segments = [s for s in parsed.path.split("/") if s]
        if len(segments) >= 3 and segments[-2] == "status":
            return segments[-1].split("?")[0]
        raise ValueError(f"Invalid tweet URL: {url}")
    
    @staticmethod
    def extract_username_from_url(url: str) -> str:
        """Extract username from URL."""
        parsed = urlparse(url)
        segments = [s for s in parsed.path.split("/") if s]
        return segments[0] if segments else ""
    
    @staticmethod
    def _parse_twitter_date(date_str: str) -> Optional[datetime]:
        """Parse Twitter date format."""
        try:
            from email.utils import parsedate_to_datetime
            return parsedate_to_datetime(date_str)
        except:
            return None


# ==================== SESSION MANAGEMENT ====================

async def establish_session(session_path: Path = DEFAULT_SESSION_PATH, headless: bool = False):
    """Establish authenticated session. Browser auto-closes on home page."""
    session_path.parent.mkdir(parents=True, exist_ok=True)
    
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=headless,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            viewport={"width": 1024, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await context.new_page()
        
        await page.goto("https://x.com/login", wait_until="networkidle")
        
        logger.info("Login page opened. Complete login in the browser...")
        
        # Wait for home page
        max_wait = 300
        start_time = asyncio.get_event_loop().time()
        
        while True:
            if "/home" in page.url:
                logger.info("✅ Home page detected!")
                await asyncio.sleep(5)
                break
            
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > max_wait:
                raise TimeoutError("Login timed out")
            
            await asyncio.sleep(1)
        
        await context.storage_state(path=str(session_path))
        await browser.close()
    
    logger.info("✅ Session saved to: %s", session_path)
    return True


def check_session(session_path: Path = DEFAULT_SESSION_PATH) -> bool:
    """Check if valid session exists."""
    if not session_path.exists():
        return False
    
    try:
        data = json.loads(session_path.read_text())
        cookies = data.get("cookies", [])
        names = {c.get("name") for c in cookies}
        return "auth_token" in names and "ct0" in names
    except:
        return False
