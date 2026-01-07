import logging
import re
from typing import List, Dict, Tuple, Generator
from ai.agent import get_agent, reset_agent

logger = logging.getLogger(__name__)

def extract_html_card(text: str) -> Tuple[str, str]:
    pattern = r'\[HTML_CARD\](.*?)\[/HTML_CARD\]'
    match = re.search(pattern, text, re.DOTALL)
    
    if match:
        html_card = match.group(1).strip()
        return "✅ Done!", html_card
    
    if "Exported to" in text:
        return text, ""
    
    if text.startswith("❌") or "not found" in text.lower() or "error" in text.lower():
        return text, ""
    
    return text, ""

def do_chat_stream_with_thinking(message: str, history: List[Dict]) -> Generator[Dict, None, None]:
    if not message.strip():
        return
    
    agent = get_agent()
    
    if not agent.is_configured():
        yield {"thinking": "", "thinking_status": "done", "response": "❌ Add OPENAI_API_KEY to .env file", "html_card": ""}
        return
    
    try:
        current_response = ""
        current_html = ""
        
        for thinking, status, text, html in agent.chat_stream_with_thinking(message):
            if html:
                clean_text, card = extract_html_card(html)
                current_html = card
                current_response = clean_text
            elif text:
                current_response = text
            
            yield {
                "thinking": thinking,
                "thinking_status": status,
                "response": current_response,
                "html_card": current_html
            }
            
    except Exception as e:
        logger.exception("Chat failed")
        yield {"thinking": "Error", "thinking_status": "done", "response": f"❌ Error: {str(e)}", "html_card": ""}

def do_chat_with_preview(message: str, history: List[Dict]) -> Tuple[str, str]:
    result_text = ""
    result_html = ""
    for data in do_chat_stream_with_thinking(message, history):
        if data.get("response"):
            result_text = data["response"]
        if data.get("html_card"):
            result_html = data["html_card"]
    return result_text, result_html

def do_clear_memory() -> Tuple[List, str]:
    reset_agent()
    return [], ""
