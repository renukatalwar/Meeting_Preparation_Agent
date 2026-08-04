import os
import requests
from dotenv import load_dotenv
from pathlib import Path

try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

# Load .env from backend/.env if needed
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
load_dotenv()


def search_company(company):
    # Try Tavily Search API if TAVILY_API_KEY is available
    tavily_key = os.getenv("TAVILY_API_KEY")
    if tavily_key and tavily_key != "your_tavily_key":
        try:
            resp = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": tavily_key,
                    "query": f"{company} company overview news products tech",
                    "max_results": 5
                },
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                results = []
                for item in data.get("results", []):
                    results.append({
                        "title": item.get("title", ""),
                        "href": item.get("url", ""),
                        "body": item.get("content", "")
                    })
                if results:
                    return results
        except Exception as err:
            print("[search_service] Tavily search failed, falling back to DuckDuckGo:", err)

    # DuckDuckGo fallback
    query = f"{company} latest news company overview"
    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query,
                    max_results=5
                )
            )
        return results
    except Exception as err:
        print("[search_service] DuckDuckGo search failed:", err)
        return []