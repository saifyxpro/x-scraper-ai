"""
MediaItem data model.
"""
from dataclasses import dataclass


@dataclass
class MediaItem:
    """Represents a media item from a tweet."""
    url: str
    type: str  # "photo", "video", "gif"
    width: int = 0
    height: int = 0
    
    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "type": self.type,
            "width": self.width,
            "height": self.height,
        }
