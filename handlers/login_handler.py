"""
Login handler.
"""
import gradio as gr
from scrapers.base import establish_session, check_session
from config import SESSION_PATH


def do_login(progress=gr.Progress()):
    """Handle login process."""
    try:
        progress(0.1, desc="Starting login...")
        establish_session(SESSION_PATH, headless=False)
        progress(1, desc="Login complete!")
        
        if check_session(SESSION_PATH):
            return "Login successful!", "**Session Active** - All features available"
        else:
            return "Login failed. Please try again.", "**No Session** - Click Login to authenticate"
    except Exception as e:
        return f"Error: {e}", "**No Session** - Click Login to authenticate"
