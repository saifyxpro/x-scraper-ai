import gradio as gr
from config import SERVER_HOST, SERVER_PORT, SESSION_PATH
from scrapers.base import check_session
from handlers import (
    do_login,
    do_scrape_tweet,
    do_scrape_profile,
    do_search_tweets,
    do_scrape_replies,
)
from handlers.chat_handler import do_chat_stream_with_thinking, do_clear_memory
from ui.renderer import render_placeholder

CUSTOM_CSS = """
#component-0 { overflow: visible !important; }
.chatbot { overflow: visible !important; }
.chatbot > div { max-height: 500px; overflow-y: auto !important; overflow-x: hidden !important; }
.message-wrap, .bubble-wrap { overflow: visible !important; }
.options-container { justify-content: flex-start !important; }
.option-button { background: #0f1419 !important; color: white !important; border-radius: 9999px !important; padding: 8px 16px !important; font-weight: 600 !important; }
#preview-panel { max-height: 550px; overflow-y: auto; overflow-x: hidden; }
#preview-panel::-webkit-scrollbar { width: 6px; }
#preview-panel::-webkit-scrollbar-track { background: transparent; }
#preview-panel::-webkit-scrollbar-thumb { background: #1d9bf0; border-radius: 3px; }
"""

def get_session_status() -> str:
    if check_session(SESSION_PATH):
        return "✅ **Session Active** - Ready to scrape!"
    return "⚠️ **No Session** - Login first to start scraping"

def create_app() -> gr.Blocks:
    with gr.Blocks(title="X Scraper", theme=gr.themes.Soft(primary_hue="blue"), css=CUSTOM_CSS) as app:
        gr.Markdown("# 𝕏 Scraper")
        gr.Markdown("*AI-Powered Twitter/X Research • No APIs, No Limits • Self-Hosted*")
        
        session_status = gr.Markdown(get_session_status())
        is_logged_in = check_session()
        
        with gr.Accordion("🔐 Session (Login first to enable scraping)", open=not is_logged_in):
            gr.Markdown("*Click Login → Browser opens → Sign in to X → Close browser when done*")
            with gr.Row():
                login_btn = gr.Button("Login", variant="primary")
                refresh_btn = gr.Button("Refresh Status")
            login_result = gr.Markdown("")
            
            def do_login_wrapper():
                result, status = do_login()
                return result, status
            
            login_btn.click(do_login_wrapper, outputs=[login_result, session_status])
            refresh_btn.click(get_session_status, outputs=[session_status])
        
        headless_mode = gr.Checkbox(value=True, visible=False)
        current_html = gr.State("")
        
        with gr.Tabs():
            with gr.TabItem("🤖 AI Chat"):
                with gr.Row():
                    with gr.Column(scale=1):
                        chatbot = gr.Chatbot(value=[], height=500, show_label=False, type="messages", autoscroll=True)
                        with gr.Row():
                            chat_input = gr.Textbox(placeholder="@elonmusk profile • latest from @openai • search #AI", show_label=False, scale=4)
                            send_btn = gr.Button("Send", variant="primary", scale=1)
                        clear_btn = gr.Button("🗑️ Clear", size="sm")
                    
                    with gr.Column(scale=1, visible=False) as preview_column:
                        close_btn = gr.Button("← Back", variant="secondary", size="sm")
                        preview_html = gr.HTML(value="", elem_id="preview-panel")
                
                def respond(message, history, stored_html):
                    if not message.strip():
                        yield "", history, stored_html, "", gr.update(visible=False)
                        return
                    
                    history = history or []
                    history.append({"role": "user", "content": message})
                    
                    final_text = ""
                    final_html = ""
                    thinking_idx = None
                    
                    for data in do_chat_stream_with_thinking(message, history[:-1]):
                        thinking = data.get("thinking", "")
                        raw_status = data.get("thinking_status", "done")
                        status = "pending" if raw_status == "pending" else "done"
                        text = data.get("response", "")
                        html = data.get("html_card", "")
                        
                        if thinking:
                            if "|" in thinking:
                                short_title, full_content = thinking.split("|", 1)
                            else:
                                short_title = thinking.split('.')[0] if '.' in thinking else thinking
                                full_content = thinking
                            
                            thinking_msg = {
                                "role": "assistant",
                                "content": full_content,
                                "metadata": {"title": short_title, "status": status}
                            }
                            if thinking_idx is not None:
                                history[thinking_idx] = thinking_msg
                            else:
                                history.append(thinking_msg)
                                thinking_idx = len(history) - 1
                        
                        if text: final_text = text
                        if html: final_html = html
                        yield "", history, stored_html, "", gr.update(visible=False)
                    
                    if final_html:
                        history.append({"role": "assistant", "content": "✅ Got it!", "options": [{"value": "show_preview", "label": "👁️ View Preview"}]})
                        yield "", history, final_html, final_html, gr.update(visible=True)
                    elif final_text:
                        history.append({"role": "assistant", "content": final_text})
                        yield "", history, stored_html, "", gr.update(visible=False)
                
                chat_input.submit(respond, [chat_input, chatbot, current_html], [chat_input, chatbot, current_html, preview_html, preview_column])
                send_btn.click(respond, [chat_input, chatbot, current_html], [chat_input, chatbot, current_html, preview_html, preview_column])
                
                def on_option_select(evt: gr.SelectData, stored_html):
                    if evt.value == "show_preview" and stored_html:
                        return stored_html, gr.update(visible=True)
                    return "", gr.update(visible=False)
                
                chatbot.option_select(on_option_select, [current_html], [preview_html, preview_column])
                close_btn.click(lambda: gr.update(visible=False), outputs=[preview_column])
                
                def clear_chat():
                    do_clear_memory()
                    return [], "", gr.update(visible=False)
                clear_btn.click(clear_chat, outputs=[chatbot, current_html, preview_column])
            
            with gr.TabItem("📝 Tweet"):
                tweet_url = gr.Textbox(label="Tweet URL", placeholder="https://x.com/user/status/123")
                tweet_btn = gr.Button("Scrape", variant="primary")
                tweet_result = gr.HTML(value=render_placeholder("Paste a tweet URL"))
                tweet_json = gr.State()
                tweet_btn.click(do_scrape_tweet, [tweet_url, headless_mode], [tweet_result, tweet_json])
            
            with gr.TabItem("👤 Profile"):
                profile_user = gr.Textbox(label="Username", placeholder="elonmusk")
                profile_btn = gr.Button("Scrape", variant="primary")
                profile_result = gr.HTML(value=render_placeholder("Enter a username"))
                profile_json = gr.State()
                profile_btn.click(do_scrape_profile, [profile_user, headless_mode], [profile_result, profile_json])
            
            with gr.TabItem("🔍 Search"):
                search_query = gr.Textbox(label="Query", placeholder="#AI OR @openai")
                search_limit = gr.Slider(5, 50, 20, step=5, label="Max Results")
                search_btn = gr.Button("Search", variant="primary")
                search_result = gr.HTML(value=render_placeholder("Enter a search query"))
                search_json = gr.State()
                search_btn.click(do_search_tweets, [search_query, search_limit, headless_mode], [search_result, search_json])
            
            with gr.TabItem("💬 Replies"):
                replies_url = gr.Textbox(label="Tweet URL", placeholder="https://x.com/user/status/123")
                replies_limit = gr.Slider(10, 100, 50, step=10, label="Max Replies")
                replies_btn = gr.Button("Scrape", variant="primary")
                replies_result = gr.HTML(value=render_placeholder("Paste a tweet URL"))
                replies_json = gr.State()
                replies_btn.click(do_scrape_replies, [replies_url, replies_limit, headless_mode], [replies_result, replies_json])
    
    return app

if __name__ == "__main__":
    app = create_app()
    app.launch(server_name=SERVER_HOST, server_port=SERVER_PORT, share=False)
