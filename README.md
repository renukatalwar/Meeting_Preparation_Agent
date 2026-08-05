# 💼 Meeting Intelligence Agent

An AI-powered agentic application that seamlessly integrates with **Google Calendar** via **Google OAuth 2.0** to extract upcoming meetings, analyze meeting context, and generate comprehensive research intelligence briefs for target companies.

---

## 🌟 Key Features

- **🔒 Strict Google OAuth 2.0 Authentication**: Secure authentication flow with Google to access users' Google Calendar read-only data without storing permanent access tokens.
- **📅 Automated Calendar Sync**: Fetches upcoming meetings for the day directly from the primary Google Calendar.
- **🏢 Intelligent Company Extraction**: Automatically parses meeting titles, descriptions, and attendee domains to extract relevant target companies.
- **🤖 Agentic Web Research & Brief Generation**: Uses Tavily Search, Web Scraping, and Google Gemini AI to analyze companies and compile detailed intelligence briefs including:
  - Company Overview & Summary
  - Recent News & Developments
  - Tech Signals & Tech Stack
  - Identified Pain Points
  - Strategic Talking Points & Icebreakers

---

## 🏗️ Architecture

```mermaid
graph TD
    User([User / Browser]) <--> Frontend[Streamlit Frontend - frontend/app.py]
    Frontend <--> |HTTP / OAuth| Backend[FastAPI Backend - backend/app.py]
    Backend <--> |OAuth 2.0| Google[Google OAuth & Calendar API]
    Backend <--> |Research Agent| Agent[LangChain / LangGraph Agent]
    Agent <--> |Search| Tavily[Tavily Search API]
    Agent <--> |Scrape| Scraper[Web Scraper Service]
    Agent <--> |LLM Synthesis| Gemini[Google Gemini AI]
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** installed
- **Google Cloud Console Project** with Google Calendar API enabled and OAuth 2.0 Web Application credentials configured.
- API keys for **Google Gemini AI** and **Tavily Search**.

---

### 📥 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/renukatalwar/Meeting_Preparation_Agent.git
   cd Meeting_Preparation_Agent
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**:
   Create a `.env` file inside the `backend/` directory with the following variables:

   ```env
   # Google OAuth Credentials
   GOOGLE_CLIENT_ID=your_google_client_id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/auth/callback

   # Frontend URL
   FRONTEND_URL=http://localhost:8501

   # AI & Search API Keys
   GEMINI_API_KEY=your_gemini_api_key
   TAVILY_API_KEY=your_tavily_api_key

   # Database (Optional fallback to local SQLite)
   DATABASE_URL=sqlite:///meeting_agent.db
   ```

---

## 🏃 Running the Application

### 1. Start the Backend API (FastAPI)

```bash
cd backend
uvicorn app:app --reload --port 8000
```
- API Documentation (Swagger UI): `http://localhost:8000/docs`

### 2. Start the Frontend App (Streamlit)

In a separate terminal window:
```bash
cd frontend
streamlit run app.py --server.port 8501
```
- Access the web interface at `http://localhost:8501`.

---

## 🔐 OAuth 2.0 Authentication Flow

1. The user opens the Streamlit application (`http://localhost:8501`).
2. An **OAuth Auth Guard** prompts the user to log in via Google.
3. Clicking **Connect Google Calendar with OAuth** redirects the user to Google's OAuth consent screen via `/auth/login`.
4. Upon authentication, Google redirects back to the backend `/auth/callback` with an authorization code.
5. The backend exchanges the code for OAuth credentials and redirects back to Streamlit with the session token.
6. Streamlit passes the token to `/meetings/sync` to fetch calendar meetings securely.

---

## 🔌 API Reference Endpoints

| Method | Endpoint | Description | Auth Required |
|---|---|---|---|
| `GET` | `/` | Health check endpoint | No |
| `GET` | `/auth/login` | Initiates Google OAuth 2.0 flow | No |
| `GET` | `/auth/url` | Returns authorization URL JSON | No |
| `GET` | `/auth/callback` | OAuth 2.0 redirect callback handler | No |
| `GET` | `/meetings/sync` | Syncs today's calendar meetings | **OAuth 2.0 Token** |
| `GET` | `/research/{company}` | Generates AI intelligence brief | No |

---

## 📁 Repository Structure

```
Meeting_Preparation_Agent/
├── backend/
│   ├── agent/                 # LangGraph / LangChain agent workflow
│   ├── routers/               # FastAPI routers (auth, meetings, research)
│   ├── services/              # Calendar, Search, Scraping, and AI services
│   ├── app.py                 # FastAPI application entrypoint
│   ├── config.py              # Configuration & Environment loader
│   ├── database.py            # SQLAlchemy database setup
│   └── models.py              # Database models
├── frontend/
│   └── app.py                 # Streamlit UI dashboard
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

---

## 📜 License

Distributed under the MIT License.