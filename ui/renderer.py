"""
HTML template rendering functions.
"""
import re
from typing import List, Optional
from models import Tweet, UserProfile
from .styles import SHARED_CSS
from .icons import VERIFIED_BADGE_SVG, REPLY_ICON, RETWEET_ICON, LIKE_ICON, VIEWS_ICON


def format_count(count: int) -> str:
    """Format large numbers for display (e.g., 1200 -> 1.2K)"""
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    elif count >= 1_000:
        return f"{count / 1_000:.1f}K"
    return str(count)


def format_date(dt) -> str:
    """Format datetime for display"""
    if dt is None:
        return ""
    try:
        return dt.strftime("%I:%M %p · %b %d, %Y")
    except:
        return ""


def escape_html(text: str) -> str:
    """Escape HTML special characters"""
    if not text:
        return ""
    return (text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;"))


def linkify_text(text: str) -> str:
    """Convert @mentions, #hashtags, and URLs to clickable links"""
    if not text:
        return ""
    
    # First escape HTML
    text = escape_html(text)
    
    # Remove t.co links (media links already shown as images/videos)
    text = re.sub(r'https?://t\.co/\S+', '', text)
    
    # Process hashtags FIRST (before any HTML is added) - only match # followed by letters/numbers, not hex colors
    # Hashtag must start with a letter after #, not a number (to avoid matching color codes like #1d9bf0)
    text = re.sub(r'#([a-zA-Z]\w*)', r'<a href="https://x.com/search?q=%23\1" class="tweet-link">#\1</a>', text)
    
    # @mentions - link to profile
    text = re.sub(r'@(\w+)', r'<a href="https://x.com/\1" class="tweet-link">@\1</a>', text)
    
    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def render_tweet_html(tweet: Tweet, is_verified: bool = None) -> str:
    """Render a tweet as HTML card"""
    
    avatar_url = f"https://unavatar.io/twitter/{tweet.author_username}"
    
    show_verified = is_verified if is_verified is not None else tweet.is_verified
    verified_html = VERIFIED_BADGE_SVG if show_verified else ""
    
    # Build media HTML - show all images/videos
    media_html = ""
    if tweet.media_urls:
        media_items = ""
        for url in tweet.media_urls:
            if ".mp4" in url or "video" in url:
                media_items += f'''
                <video controls style="width:100%; max-height:400px; border-radius:12px; margin-bottom:8px;">
                    <source src="{url}" type="video/mp4">
                </video>
                '''
            else:
                media_items += f'<img src="{url}" alt="Media" style="width:100%; border-radius:12px; margin-bottom:8px;">'
        
        media_html = f'''
        <div class="tweet-media" style="padding: 0 16px 12px;">
            {media_items}
        </div>
        '''
    
    html = f'''
    {SHARED_CSS}
    <style>
        .nav-btn-container {{ padding: 16px; }}
        .nav-btn, .nav-btn:link, .nav-btn:visited, .nav-btn:hover, .nav-btn:active {{
            display: flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            background-color: #0f1419;
            color: #ffffff !important;
            border: none;
            height: 44px;
            border-radius: 9999px;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            text-decoration: none !important;
            font-family: var(--font-stack);
        }}
        .nav-btn:hover {{ opacity: 0.9; }}
    </style>
    <div class="tweet-card">
        <div class="tweet-header">
            <div class="avatar">
                <img src="{avatar_url}" alt="{tweet.author_name}">
            </div>
            <div class="user-meta">
                <div class="name-row">
                    <span class="display-name">{escape_html(tweet.author_name)}</span>
                    {verified_html}
                </div>
                <div class="handle">@{tweet.author_username}</div>
            </div>
        </div>
        
        <div class="tweet-content">{linkify_text(tweet.text)}</div>
        
        {media_html}
        
        <div class="tweet-metadata">
            <span>{format_date(tweet.created_at)}</span>
            <span>·</span>
            <span><strong>{format_count(tweet.view_count)}</strong> Views</span>
        </div>
        
        <div class="tweet-actions">
            <div class="action-item">{REPLY_ICON}<span>{format_count(tweet.reply_count)}</span></div>
            <div class="action-item">{RETWEET_ICON}<span>{format_count(tweet.retweet_count)}</span></div>
            <div class="action-item">{LIKE_ICON}<span>{format_count(tweet.like_count)}</span></div>
        </div>
        
        <div class="nav-btn-container">
            <a href="{tweet.permalink}" class="nav-btn" target="_blank" rel="noopener">Go to Tweet</a>
        </div>
    </div>
    '''
    return html


def render_profile_html(profile: UserProfile) -> str:
    """Render a user profile as HTML card"""
    
    verified_html = VERIFIED_BADGE_SVG if profile.is_blue_verified or profile.is_verified else ""
    
    banner_url = profile.banner_image_url or "https://via.placeholder.com/600x200/333/333"
    avatar_url = profile.profile_image_url or f"https://unavatar.io/twitter/{profile.username}"
    
    bio_html = f'<div class="profile-bio">{escape_html(profile.bio)}</div>' if profile.bio else ""
    
    html = f'''
    {SHARED_CSS}
    <style>
        .nav-btn-container {{ padding: 16px; }}
        .nav-btn, .nav-btn:link, .nav-btn:visited, .nav-btn:hover, .nav-btn:active {{
            display: flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            background-color: #0f1419;
            color: #ffffff !important;
            border: none;
            height: 44px;
            border-radius: 9999px;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            text-decoration: none !important;
            font-family: var(--font-stack);
        }}
        .nav-btn:hover {{ opacity: 0.9; }}
    </style>
    <div class="profile-card">
        <div class="profile-banner">
            <img src="{banner_url}" alt="Banner">
        </div>
        
        <div class="profile-info">
            <div class="profile-avatar">
                <img src="{avatar_url}" alt="{profile.name}">
            </div>
            
            <div class="profile-details">
                <div class="profile-name">
                    {escape_html(profile.name)}
                    {verified_html}
                </div>
                <div class="profile-handle">@{profile.username}</div>
                
                {bio_html}
                
                <div class="profile-stats">
                    <span><span class="stat-val">{format_count(profile.following_count)}</span> Following</span>
                    <span><span class="stat-val">{format_count(profile.followers_count)}</span> Followers</span>
                </div>
            </div>
        </div>
        
        <div class="nav-btn-container">
            <a href="https://x.com/{profile.username}" class="nav-btn" target="_blank" rel="noopener">Go to Profile</a>
        </div>
    </div>
    '''
    return html


def render_replies_html(replies: List[Tweet], verified_users: Optional[set] = None, tweet_url: str = "") -> str:
    """Render a list of replies as HTML"""
    
    verified_users = verified_users or set()
    
    replies_html = ""
    for reply in replies:
        avatar_url = f"https://unavatar.io/twitter/{reply.author_username}"
        is_verified = reply.is_verified or reply.author_username in verified_users
        verified_html = VERIFIED_BADGE_SVG if is_verified else ""
        
        timestamp = ""
        if reply.created_at:
            try:
                timestamp = reply.created_at.strftime("%Hh")
            except:
                timestamp = ""
        
        replies_html += f'''
        <div class="reply-item">
            <div class="avatar">
                <img src="{avatar_url}" alt="{reply.author_name}">
            </div>
            <div class="reply-content">
                <div class="reply-header">
                    <span class="display-name">{escape_html(reply.author_name)}</span>
                    {verified_html}
                    <span class="handle">@{reply.author_username}</span>
                    <span class="dot">·</span>
                    <span class="timestamp">{timestamp}</span>
                </div>
                <div class="reply-text">{linkify_text(reply.text)}</div>
                <div class="reply-actions">
                    <div class="action-item">{REPLY_ICON}<span>{format_count(reply.reply_count)}</span></div>
                    <div class="action-item">{RETWEET_ICON}<span>{format_count(reply.retweet_count)}</span></div>
                    <div class="action-item">{LIKE_ICON}<span>{format_count(reply.like_count)}</span></div>
                    <div class="action-item">{VIEWS_ICON}<span>{format_count(reply.view_count)}</span></div>
                </div>
            </div>
        </div>
        '''
    
    html = f'''
    {SHARED_CSS}
    <style>
        .nav-btn-container {{ padding: 16px; }}
        .nav-btn, .nav-btn:link, .nav-btn:visited, .nav-btn:hover, .nav-btn:active {{
            display: flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            background-color: #0f1419;
            color: #ffffff !important;
            border: none;
            height: 44px;
            border-radius: 9999px;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            text-decoration: none !important;
            font-family: var(--font-stack);
        }}
        .nav-btn:hover {{ opacity: 0.9; }}
    </style>
    <div class="replies-card">
        <div style="padding: 16px; font-weight: 800; font-size: 20px; border-bottom: 1px solid var(--border-color);">
            {len(replies)} Replies
        </div>
        {replies_html}
        
        <div class="nav-btn-container">
            <a href="{tweet_url}" class="nav-btn" target="_blank" rel="noopener">Go to Tweet</a>
        </div>
    </div>
    '''
    return html


def render_search_html(tweets: list, query: str = "") -> str:
    """Render search results as HTML cards"""
    
    if not tweets:
        return render_placeholder("No tweets found")
    
    tweets_html = ""
    for tweet in tweets:
        avatar_url = f"https://unavatar.io/twitter/{tweet.author_username}"
        verified_html = VERIFIED_BADGE_SVG if tweet.is_verified else ""
        
        tweets_html += f'''
        <div class="search-item" style="padding: 12px 16px; border-bottom: 1px solid var(--border-color); display: flex; gap: 12px;">
            <div class="avatar">
                <img src="{avatar_url}" alt="{tweet.author_name}">
            </div>
            <div style="flex: 1; min-width: 0;">
                <div class="name-row" style="display: flex; align-items: center; gap: 4px; flex-wrap: wrap;">
                    <span class="display-name">{escape_html(tweet.author_name)}</span>
                    {verified_html}
                    <span class="handle">@{tweet.author_username}</span>
                    <span style="color: var(--secondary-text);">·</span>
                    <span style="color: var(--secondary-text);">{format_date(tweet.created_at)}</span>
                </div>
                <div style="margin-top: 4px; font-size: 15px; line-height: 20px; color: var(--primary-text);">{linkify_text(tweet.text)}</div>
                <div class="tweet-actions" style="display: flex; gap: 24px; margin-top: 8px; justify-content: flex-start; padding: 0; border: none;">
                    <div class="action-item">{REPLY_ICON}<span>{format_count(tweet.reply_count)}</span></div>
                    <div class="action-item">{RETWEET_ICON}<span>{format_count(tweet.retweet_count)}</span></div>
                    <div class="action-item">{LIKE_ICON}<span>{format_count(tweet.like_count)}</span></div>
                    <div class="action-item">{VIEWS_ICON}<span>{format_count(tweet.view_count)}</span></div>
                </div>
            </div>
        </div>
        '''
    
    html = f'''
    {SHARED_CSS}
    <div class="replies-card">
        <div style="padding: 16px; font-weight: 800; font-size: 20px; border-bottom: 1px solid var(--border-color);">
            {len(tweets)} Results {f'for "{escape_html(query)}"' if query else ''}
        </div>
        {tweets_html}
    </div>
    '''
    return html


def render_placeholder(message: str = "Results will appear here") -> str:
    """Render a placeholder message"""
    return f'''
    <div style="padding: 40px; text-align: center; color: #536471; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
        <p style="font-size: 15px;">{message}</p>
    </div>
    '''
