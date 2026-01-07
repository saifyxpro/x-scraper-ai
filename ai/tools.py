"""
Tool definitions with export capability.
"""
import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Any, Dict

from scrapers import scrape_tweet, scrape_profile, search_tweets, scrape_replies
from ui.renderer import render_tweet_html, render_profile_html, render_search_html, render_replies_html
from config import EXPORT_DIR
from .web_search import web_search

logger = logging.getLogger(__name__)

# Store last scraped data for export
_last_data = {"type": None, "data": None}

# Tool definitions for OpenAI function calling
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "scrape_profile",
            "description": "Get a user's profile. Use for: 'who is @user', '@user profile'",
            "parameters": {
                "type": "object",
                "properties": {
                    "username": {"type": "string", "description": "Username without @"}
                },
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "latest_posts",
            "description": "Get latest tweets from a user. Use for: 'latest from @user', 'recent tweets'",
            "parameters": {
                "type": "object",
                "properties": {
                    "username": {"type": "string", "description": "Username without @"},
                    "count": {"type": "integer", "description": "Number of tweets (default 5)"}
                },
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scrape_tweet",
            "description": "Get tweet details by URL",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Tweet URL"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_tweets",
            "description": "Search tweets by keyword or hashtag",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "limit": {"type": "integer", "description": "Max results (default 10)"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function", 
        "function": {
            "name": "scrape_replies",
            "description": "Get replies to a tweet",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Tweet URL"},
                    "limit": {"type": "integer", "description": "Max replies"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "export_data",
            "description": "Export/save/generate file from last scraped data. Use for: 'export', 'save', 'generate txt', 'download json'",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "Optional filename without extension"},
                    "format": {"type": "string", "description": "File format: 'json' or 'txt' (default: json)"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for general info",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }
    }
]


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    """Execute tool and return result."""
    global _last_data
    
    try:
        if tool_name == "scrape_profile":
            profile = asyncio.run(scrape_profile(arguments["username"], headless=True))
            if profile:
                _last_data = {"type": "profile", "data": profile.__dict__, "username": arguments["username"]}
                html = render_profile_html(profile)
                return f"[HTML_CARD]{html}[/HTML_CARD]"
            return "Profile not found"
        
        elif tool_name == "latest_posts":
            username = arguments["username"].replace("@", "")
            count = min(arguments.get("count", 5), 20)
            query = f"from:{username}"
            tweets = asyncio.run(search_tweets(query, limit=count, headless=True))
            if tweets:
                _last_data = {"type": "tweets", "data": [t.__dict__ for t in tweets], "username": username}
                html = render_search_html(tweets, f"Latest from @{username}")
                return f"[HTML_CARD]{html}[/HTML_CARD]"
            return f"No tweets found from @{username}"
        
        elif tool_name == "scrape_tweet":
            tweet = asyncio.run(scrape_tweet(arguments["url"], headless=True))
            if tweet:
                _last_data = {"type": "tweet", "data": tweet.__dict__}
                html = render_tweet_html(tweet)
                return f"[HTML_CARD]{html}[/HTML_CARD]"
            return "Tweet not found"
        
        elif tool_name == "search_tweets":
            limit = arguments.get("limit", 10)
            tweets = asyncio.run(search_tweets(arguments["query"], limit=limit, headless=True))
            if tweets:
                _last_data = {"type": "search", "data": [t.__dict__ for t in tweets], "query": arguments["query"]}
                html = render_search_html(tweets, arguments["query"])
                return f"[HTML_CARD]{html}[/HTML_CARD]"
            return "No tweets found"
        
        elif tool_name == "scrape_replies":
            limit = arguments.get("limit", 20)
            replies = asyncio.run(scrape_replies(arguments["url"], limit=limit, headless=True))
            if replies:
                _last_data = {"type": "replies", "data": [r.__dict__ for r in replies]}
                html = render_replies_html(replies, tweet_url=arguments["url"])
                return f"[HTML_CARD]{html}[/HTML_CARD]"
            return "No replies found"
        
        elif tool_name == "export_data":
            if not _last_data["data"]:
                return "No data to export. Scrape something first!"
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = arguments.get("filename") or f"{_last_data['type']}_{timestamp}"
            fmt = arguments.get("format", "json").lower()
            
            if fmt == "txt":
                filename = f"{base_name}.txt"
                filepath = EXPORT_DIR / filename
                
                # Format as readable text
                lines = [f"=== {_last_data['type'].upper()} EXPORT ===\n"]
                lines.append(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                data = _last_data["data"]
                if isinstance(data, list):
                    for i, item in enumerate(data, 1):
                        lines.append(f"--- Item {i} ---\n")
                        for k, v in item.items():
                            if v:
                                lines.append(f"{k}: {v}\n")
                        lines.append("\n")
                else:
                    for k, v in data.items():
                        if v:
                            lines.append(f"{k}: {v}\n")
                
                with open(filepath, "w", encoding="utf-8") as f:
                    f.writelines(lines)
            else:
                filename = f"{base_name}.json"
                filepath = EXPORT_DIR / filename
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(_last_data, f, indent=2, default=str, ensure_ascii=False)
            
            return f"✅ Exported to `exports/{filename}`"
        
        elif tool_name == "web_search":
            return web_search(arguments["query"])
        
        else:
            return f"Unknown tool: {tool_name}"
    
    except Exception as e:
        logger.exception(f"Tool {tool_name} failed")
        return f"Error: {str(e)}"
