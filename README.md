# 𝕏 Scraper

**AI-Powered Twitter/X Research Tool** — No APIs, No Limits, Self-Hosted

![Gradio](https://img.shields.io/badge/Gradio-6.2.0-blue)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--5-green)
![Python](https://img.shields.io/badge/Python-3.10+-yellow)
![Crawlee](https://img.shields.io/badge/Crawlee-Playwright-orange)
![License](https://img.shields.io/badge/License-MIT-purple)

## 🎬 Demo

https://github.com/user-attachments/assets/demo.mp4

## 📸 Screenshots

### AI Chat
![AI Chat](assets/ai-chat-demo.png)

### Profile Scraping
![Profile](assets/profile-demo.png)

### Tweet Scraping
![Tweet](assets/tweet-demo.png)

### Search
![Search](assets/search-demo.png)

### Replies
![Replies](assets/replies-demo.png)

## ✨ Features

### 🤖 AI Chat Agent
- Natural language interface to scrape Twitter/X
- Tool calling with OpenAI GPT-5
- Web search integration (DuckDuckGo)
- Conversation memory (clears on restart)
- Rich HTML card previews in chat

### 📝 Tweet Scraping
- Full tweet content with media
- Engagement metrics (likes, retweets, replies, views)
- Verified badge display
- Clickable @mentions and #hashtags

### 👤 Profile Scraping
- Bio, followers, following counts
- Profile and banner images
- Verification status
- Tweet count and join date

### 🔍 Tweet Search
- Advanced search operators
- Multiple results with engagement stats
- Verified user filtering

### 💬 Reply Scraping
- Get all replies to any tweet
- Author info and engagement metrics
- Nested conversation threads

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure OpenAI API Key

Create a `.env` file:

```env
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. Run the App

```bash
python app.py
```

Open http://localhost:7860 in your browser.

### 4. Login to Twitter/X

Click **Login to X** button and complete the login in the browser window that opens. Your session is saved for future use.

## 📁 Project Structure

```
twitter-gradio-scraper/
├── app.py                 # Main Gradio application
├── config.py              # Configuration and paths
├── requirements.txt       # Python dependencies
├── .env                   # API keys (create this)
│
├── ai/                    # AI Agent
│   ├── agent.py           # OpenAI integration
│   ├── tools.py           # Tool definitions
│   └── web_search.py      # DuckDuckGo search
│
├── handlers/              # Request handlers
│   ├── chat_handler.py    # AI chat
│   ├── tweet_handler.py   # Tweet scraping
│   ├── profile_handler.py # Profile scraping
│   ├── search_handler.py  # Tweet search
│   └── replies_handler.py # Reply scraping
│
├── models/                # Data models
│   ├── tweet.py           # Tweet dataclass
│   ├── profile.py         # UserProfile dataclass
│   └── media.py           # MediaItem dataclass
│
├── scrapers/              # Twitter scrapers
│   ├── base.py            # AuthenticatedScraper
│   ├── tweet_scraper.py
│   ├── profile_scraper.py
│   ├── search_scraper.py
│   └── reply_scraper.py
│
├── ui/                    # UI components
│   ├── styles.py          # CSS styles
│   ├── icons.py           # SVG icons
│   └── renderer.py        # HTML templates
│
└── storage/               # Session storage
    └── session.json       # Saved login session
```

## 🎯 AI Chat Examples

Try these prompts in the AI Chat tab:

### 👤 Profile Commands
- `@elonmusk profile` - Get user profile card
- `Who is @openai on Twitter?` - Profile with context
- `Show me @billgates` - Quick profile lookup

### 📰 Latest Posts
- `Latest from @elonmusk` - Recent tweets from user
- `What is @openai posting?` - Get recent activity
- `Show me 10 tweets from @NASA` - Specify count

### 🔍 Tweet Search
- `Search #AI tweets` - Hashtag search
- `Find tweets about machine learning` - Topic search
- `Search tweets mentioning @OpenAI` - Mention search

### 💬 Replies & Threads
- `Get replies to https://x.com/...` - Scrape tweet replies
- `Show comments on this tweet: [URL]` - Same as replies

### 🌐 General Questions (Web Search)
- `Who is Elon Musk?` - General knowledge
- `What is ChatGPT?` - Explanations
- `Tell me about Tesla` - Company info

### 📁 Export Data
- `Export to JSON` - Save last scraped data
- `Generate txt file` - Export as text
- `Save this data` - Quick export

## 🔧 Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `OPENAI_MODEL` | Model to use | `gpt-5-mini-2025-08-07` |
| `SERVER_HOST` | Server host | `0.0.0.0` |
| `SERVER_PORT` | Server port | `7860` |

## 📋 Requirements

- Python 3.10+
- Gradio 6.2.0+
- OpenAI 2.14.0+
- Playwright 1.57.0+
- Valid Twitter/X account

## 🛠️ Tech Stack

- **UI**: Gradio 6.x with Soft theme
- **AI**: OpenAI GPT-5 with function calling
- **Scraping**: Playwright (authenticated sessions)
- **Search**: DuckDuckGo (ddgs)
- **Styling**: Twitter/X-style HTML cards

## ⚠️ Disclaimer

This tool is for educational and research purposes only. Respect Twitter/X's Terms of Service and rate limits. Do not use for spam, harassment, or any malicious activities.

## 📄 License

MIT License - See LICENSE file for details.

---

Built with ❤️ using Gradio + OpenAI + Playwright
