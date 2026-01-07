"""
Shared CSS styles for HTML templates.
Uses Twitter's Chirp font with Segoe UI fallback.
"""

SHARED_CSS = """
<style>
/* Twitter Chirp font - hosted via CDN */
@font-face {
    font-family: 'Chirp';
    src: url('https://abs.twimg.com/fonts/chirp-regular-web.woff2') format('woff2');
    font-weight: 400;
    font-style: normal;
}
@font-face {
    font-family: 'Chirp';
    src: url('https://abs.twimg.com/fonts/chirp-medium-web.woff2') format('woff2');
    font-weight: 500;
    font-style: normal;
}
@font-face {
    font-family: 'Chirp';
    src: url('https://abs.twimg.com/fonts/chirp-bold-web.woff2') format('woff2');
    font-weight: 700;
    font-style: normal;
}
@font-face {
    font-family: 'Chirp';
    src: url('https://abs.twimg.com/fonts/chirp-heavy-web.woff2') format('woff2');
    font-weight: 800;
    font-style: normal;
}

:root {
    --primary-text: #0f1419;
    --secondary-text: #536471;
    --border-color: #eff3f4;
    --bg-color: #ffffff;
    --twitter-blue: #1d9bf0;
    --font-stack: 'Chirp', 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
}
.tweet-card, .profile-card, .replies-card {
    background: var(--bg-color);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    font-family: var(--font-stack);
    max-width: 600px;
    overflow: hidden;
}
.tweet-header { display: flex; padding: 12px 16px 0; gap: 12px; }
.avatar { width: 48px; height: 48px; flex-shrink: 0; }
.avatar img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; }
.user-meta { display: flex; flex-direction: column; }
.name-row { display: flex; align-items: center; gap: 4px; }
.display-name { font-weight: 700; font-size: 15px; color: var(--primary-text); }
.verified-badge { width: 18px; height: 18px; flex-shrink: 0; }
.verified-badge path { fill: var(--twitter-blue); }
.handle { color: var(--secondary-text); font-size: 15px; }
.tweet-content { padding: 0 16px 12px; font-size: 17px; line-height: 24px; color: var(--primary-text); white-space: pre-wrap; }
.tweet-media img, .tweet-media video { max-width: 100%; border-radius: 16px; }
.tweet-metadata { padding: 0 16px 12px; color: var(--secondary-text); font-size: 15px; display: flex; gap: 4px; }
.tweet-actions { display: flex; justify-content: space-around; padding: 12px 16px; border-top: 1px solid var(--border-color); }
.action-item { display: flex; align-items: center; gap: 8px; color: var(--secondary-text); cursor: pointer; }
.action-item:hover { color: var(--twitter-blue); }
.action-item svg { width: 18px; height: 18px; fill: currentColor; }
.profile-banner { height: 200px; background: #cfd9de; overflow: hidden; }
.profile-banner img { width: 100%; height: 100%; object-fit: cover; }
.profile-info { padding: 12px 16px 16px; position: relative; }
.profile-avatar { width: 120px; height: 120px; border-radius: 50%; border: 4px solid var(--bg-color); overflow: hidden; position: absolute; top: -60px; left: 16px; background: var(--bg-color); z-index: 1; }
.profile-avatar img { width: 100%; height: 100%; object-fit: cover; }
.profile-details { padding-top: 70px; }
.profile-name { font-weight: 800; font-size: 20px; color: var(--primary-text); display: flex; align-items: center; gap: 4px; }
.profile-handle { color: var(--secondary-text); font-size: 15px; margin-bottom: 12px; }
.profile-bio { color: var(--primary-text); font-size: 15px; line-height: 20px; margin-bottom: 12px; }
.profile-stats { display: flex; gap: 20px; color: var(--secondary-text); font-size: 15px; }
.profile-stats .stat-val { font-weight: 700; color: var(--primary-text); }
.replies-card .reply-item { padding: 12px 16px; border-bottom: 1px solid var(--border-color); display: flex; gap: 12px; }
.reply-content { flex: 1; }
.reply-header { display: flex; align-items: center; gap: 4px; flex-wrap: wrap; }
.reply-text { margin-top: 4px; font-size: 15px; line-height: 20px; color: var(--primary-text); }
.reply-actions { display: flex; gap: 24px; margin-top: 8px; }
.dot { color: var(--secondary-text); }
.timestamp { color: var(--secondary-text); }
.tweet-link { color: var(--twitter-blue); text-decoration: none; }
.tweet-link:hover { text-decoration: underline; }
</style>
"""
