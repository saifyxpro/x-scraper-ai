"""
UserProfile data model.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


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
    
    def to_dict(self) -> dict:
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
