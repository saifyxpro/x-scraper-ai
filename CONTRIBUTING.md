# Contributing to X Scraper

Thank you for your interest in contributing! 🙌

## How to Contribute

### Reporting Bugs
1. Check if the issue already exists
2. Create a new issue with:
   - Clear title
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable

### Feature Requests
1. Open an issue with `[Feature]` prefix
2. Describe the feature and use case
3. Provide examples if possible

### Pull Requests
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `python -m pytest`
5. Commit: `git commit -m 'Add amazing feature'`
6. Push: `git push origin feature/amazing-feature`
7. Open a Pull Request

## Development Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/x-scraper.git
cd x-scraper

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Set up environment
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Run the app
python app.py
```

## Code Style
- Follow PEP 8
- Use type hints
- Keep functions small and focused
- Write descriptive commit messages

## Project Structure
```
x-scraper/
├── app.py           # Main Gradio app
├── ai/              # AI agent and tools
├── handlers/        # Request handlers
├── scrapers/        # Playwright scrapers
├── ui/              # UI components
└── models/          # Data models
```

## Need Help?
- Open an issue
- Tag maintainers for review

Thank you for contributing! 🚀
