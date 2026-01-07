"""
Web search using DDGS (DuckDuckGo Search).
"""
import logging

logger = logging.getLogger(__name__)


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web using DuckDuckGo and return results."""
    try:
        from ddgs import DDGS
        
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "body": r.get("body", ""),
                    "url": r.get("href", "")
                })
        
        if not results:
            return "No search results found"
        
        # Format results as readable text
        output = []
        for i, r in enumerate(results, 1):
            output.append(f"{i}. **{r['title']}**\n   {r['body']}\n   URL: {r['url']}")
        
        return "\n\n".join(output)
    
    except ImportError:
        return "Web search not available. Install: pip install ddgs"
    except Exception as e:
        logger.exception("Web search failed")
        return f"Search error: {str(e)}"
