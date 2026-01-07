import json
import logging
import os
import time
from typing import List, Dict, Any, Optional, Generator, Tuple
from openai import OpenAI
from .tools import TOOLS, execute_tool

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a friendly AI assistant with Twitter/X tools and web search.

TOOL SELECTION:
- scrape_profile: ONLY for "@username", "X profile", "Twitter profile"  
- latest_posts: ONLY for "latest tweets", "recent posts from @user"
- search_tweets: ONLY for "search tweets", "#hashtag", "find tweets"
- web_search: For general questions like "who is", "what is", "tell me about"

IMPORTANT RULES:
1. If user asks to "summarize" data you just showed, provide a TEXT summary based on what you know. Do NOT call the same tool again.
2. After showing a profile/tweets, if user asks follow-up questions, answer from your knowledge or the data just retrieved.
3. Only call tools for NEW data requests, not for summarizing existing data.

Keep responses friendly and concise!"""


class AIAgent:
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-5-mini-2025-08-07"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = None
        self.conversation_history: List[Dict[str, Any]] = []
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
    
    def is_configured(self) -> bool:
        return bool(self.api_key and self.client)
    
    def clear_memory(self):
        self.conversation_history = []
    
    def chat_stream_with_thinking(self, user_message: str) -> Generator[Tuple[str, str, str, str], None, None]:
        if not self.is_configured():
            yield "", "done", "❌ Add OPENAI_API_KEY to .env file", ""
            return
        
        self.conversation_history.append({"role": "user", "content": user_message})
        
        try:
            messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.conversation_history
            start_time = time.time()
            
            yield "Analyzing what the user is asking for...", "pending", "", ""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )
            
            assistant_message = response.choices[0].message
            
            if assistant_message.tool_calls:
                tool_name = assistant_message.tool_calls[0].function.name
                tool_args = json.loads(assistant_message.tool_calls[0].function.arguments)
                
                if tool_name == "scrape_profile":
                    title = f"Fetching @{tool_args.get('username', 'user')} profile..."
                    content = f"User asked for @{tool_args.get('username', 'user')} profile. Let me fetch their Twitter/X profile data..."
                elif tool_name == "latest_posts":
                    title = f"Loading tweets from @{tool_args.get('username', 'user')}..."
                    content = f"User wants to see recent tweets from @{tool_args.get('username', 'user')}. Fetching their latest posts..."
                elif tool_name == "search_tweets":
                    title = f"Searching: {tool_args.get('query', '')}..."
                    content = f"Searching Twitter for: {tool_args.get('query', '')}. Let me find relevant tweets..."
                elif tool_name == "scrape_tweet":
                    title = "Loading tweet..."
                    content = "User shared a tweet URL. Let me load the full tweet details..."
                elif tool_name == "scrape_replies":
                    title = "Fetching replies..."
                    content = "User wants to see replies. Fetching tweet replies..."
                elif tool_name == "web_search":
                    title = f"Searching: {tool_args.get('query', '')}..."
                    content = f"This is a general question. Let me search the web for: {tool_args.get('query', '')}..."
                elif tool_name == "export_data":
                    title = "Exporting data..."
                    content = "User wants to export data. Saving to file..."
                else:
                    title = f"Running {tool_name}..."
                    content = f"Processing request using {tool_name}..."
                
                yield title + "|" + content, "pending", "", ""
                
                results = []
                tool_names = []
                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_names.append(tool_name)
                    arguments = json.loads(tool_call.function.arguments)
                    logger.info(f"Tool: {tool_name}")
                    result = execute_tool(tool_name, arguments)
                    results.append(result)
                
                duration = time.time() - start_time
                combined_result = "\n".join(results)
                
                if "web_search" in tool_names:
                    yield f"Searched web ({duration:.1f}s)", "done", "", ""
                    
                    self.conversation_history.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [{"id": tc.id, "type": "function", "function": {"name": tc.function.name, "arguments": tc.function.arguments}} for tc in assistant_message.tool_calls]
                    })
                    
                    for i, tool_call in enumerate(assistant_message.tool_calls):
                        self.conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": results[i] if i < len(results) else ""
                        })
                    
                    stream = self.client.chat.completions.create(
                        model=self.model,
                        messages=[{"role": "system", "content": "Summarize conversationally in 2-3 sentences."}] + self.conversation_history,
                        stream=True
                    )
                    
                    full_response = ""
                    for chunk in stream:
                        if chunk.choices[0].delta.content:
                            text = chunk.choices[0].delta.content
                            full_response += text
                            yield f"Done ({duration:.1f}s)", "done", full_response, ""
                    
                    self.conversation_history.append({"role": "assistant", "content": full_response})
                else:
                    yield f"Done ({duration:.1f}s)", "done", "", combined_result
                    self.conversation_history.append({"role": "assistant", "content": "Done"})
            
            else:
                duration = time.time() - start_time
                yield f"Thinking ({duration:.1f}s)", "done", "", ""
                
                stream = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    stream=True
                )
                
                full_response = ""
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        text = chunk.choices[0].delta.content
                        full_response += text
                        yield f"Done ({duration:.1f}s)", "done", full_response, ""
                
                self.conversation_history.append({"role": "assistant", "content": full_response})
        
        except Exception as e:
            logger.exception("Chat failed")
            yield "Error", "done", f"❌ Error: {str(e)}", ""
    
    def chat(self, user_message: str) -> str:
        result = ""
        for _, _, text, html in self.chat_stream_with_thinking(user_message):
            if html: result = html
            elif text: result = text
        return result


_agent: Optional[AIAgent] = None

def get_agent() -> AIAgent:
    global _agent
    if _agent is None:
        _agent = AIAgent()
    return _agent

def reset_agent():
    global _agent
    if _agent:
        _agent.clear_memory()
