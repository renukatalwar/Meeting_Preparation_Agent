from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

# Auto-detect Render external URL for GOOGLE_REDIRECT_URI if running on Render
render_url = os.getenv("RENDER_EXTERNAL_URL")
if os.getenv("GOOGLE_REDIRECT_URI"):
    GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
elif render_url:
    GOOGLE_REDIRECT_URI = f"{render_url.rstrip('/')}/auth/callback"
else:
    GOOGLE_REDIRECT_URI = "https://meeting-preparation-agent-3qui.onrender.com/auth/callback"

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8501")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
DATABASE_URL = "sqlite:///meeting_agent.db"

