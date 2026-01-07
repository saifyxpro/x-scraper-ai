"""
Tweet data model.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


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
    
    def to_dict(self) -> dict:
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
