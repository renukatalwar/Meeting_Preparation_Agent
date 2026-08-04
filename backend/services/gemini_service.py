import os
from dotenv import load_dotenv
import google.generativeai as genai

from pathlib import Path

# Load .env from backend/.env if needed
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if api_key:
    os.environ["GOOGLE_API_KEY"] = api_key
    genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-3.6-flash")


def generate_company_brief(company, search_results, website_content):

    search_context = ""

    for result in search_results:
        search_context += f"""
Title: {result.get('title', '')}
URL: {result.get('href', '')}
Snippet: {result.get('body', '')}

"""

    prompt = f"""
You are an expert Meeting Intelligence Agent.

Your task is to prepare a meeting brief.

Company:
{company}

Search Results:
{search_context}

Website Content:
{website_content}

Generate the response ONLY in JSON.

{{
    "company_summary":"",
    "recent_news":[
        "",
        "",
        ""
    ],
    "tech_signals":"",
    "pain_points":"",
    "talking_points":[
        "",
        "",
        ""
    ]
}}

Use ONLY the information provided above.
If some information is unavailable, write "Not Found".
"""

    response = model.generate_content(prompt)

    return response.text