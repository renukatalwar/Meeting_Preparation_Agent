import sys
import os
import json

# Suppress harmless Windows asyncio Proactor socket connection reset logs (WinError 10054)
if sys.platform == "win32":
    try:
        from asyncio.proactor_events import _ProactorBasePipeTransport
        _orig_call_connection_lost = _ProactorBasePipeTransport._call_connection_lost
        def _silent_call_connection_lost(self, exc=None):
            try:
                _orig_call_connection_lost(self, exc)
            except (ConnectionResetError, OSError):
                pass
        _ProactorBasePipeTransport._call_connection_lost = _silent_call_connection_lost
    except Exception:
        pass

import streamlit as st
import requests
import urllib.parse

st.set_page_config(page_title="Meeting Intelligence Agent", page_icon="💼", layout="wide")

# Determine Backend URL (Production or Local Fallback)
DEFAULT_BACKEND = os.getenv("BACKEND_URL", "https://meeting-preparation-agent-3qui.onrender.com")

# Auto-detect current frontend URL for OAuth redirect back
default_frontend = os.getenv("FRONTEND_URL", "").rstrip("/")
if not default_frontend:
    try:
        headers = getattr(st.context, "headers", {})
        host = headers.get("x-forwarded-host") or headers.get("host") or headers.get("Host")
        if host:
            host = host.split(",")[0].strip()
            proto = headers.get("x-forwarded-proto", "https" if ("streamlit.app" in host or "streamlit" in host) else "http")
            default_frontend = f"{proto}://{host}"
    except Exception:
        pass

if not default_frontend:
    default_frontend = "http://localhost:8501"

with st.sidebar:
    st.header("⚙️ Settings & Auth")
    BACKEND_URL = st.text_input("Backend API Base URL", value=DEFAULT_BACKEND).rstrip("/")
    FRONTEND_URL = st.text_input("Frontend App URL", value=default_frontend, help="URL of this Streamlit app (e.g. https://your-app.streamlit.app)").rstrip("/")
    
    if "localhost" in FRONTEND_URL and "onrender.com" in BACKEND_URL:
        st.warning("⚠️ Change 'Frontend App URL' above to your public Streamlit URL (e.g. https://...streamlit.app)")

    # Handle OAuth Token in Query Parameters
    query_params = st.query_params
    if "token" in query_params:
        st.session_state["google_token"] = query_params["token"]
        st.query_params.clear()
        st.success("Google Calendar connected successfully!")
        st.rerun()

    if "error" in query_params:
        st.error(f"Authentication error: {query_params['error']}")

    google_token = st.session_state.get("google_token")

    st.subheader("🔑 Google Account Status")
    if google_token:
        st.success("✅ Google Calendar Connected")
        if st.button("🚪 Disconnect Account"):
            st.session_state.pop("google_token", None)
            st.rerun()
    else:
        st.info("Log in with Google to sync your calendar meetings.")
        login_url = f"{BACKEND_URL}/auth/login?redirect_url={urllib.parse.quote(FRONTEND_URL)}"
        st.link_button("📅 Connect Google Calendar", login_url, use_container_width=True)

st.title("💼 Meeting Intelligence Agent")

# Sync Meetings
params = {}
if google_token:
    params["token"] = google_token

try:
    response = requests.get(f"{BACKEND_URL}/meetings/sync", params=params, timeout=10)
    if response.status_code == 200:
        meetings = response.json()
        if not meetings:
            st.info("No upcoming meetings found for today.")
        for idx, meeting in enumerate(meetings):
            with st.container():
                st.subheader(meeting.get("title", "Untitled Meeting"))
                col1, col2 = st.columns(2)
                with col1:
                    st.write("🏢 **Company:**", meeting.get("company") or "Unknown")
                    st.write("🕒 **Time:**", meeting.get("time") or "N/A")
                with col2:
                    attendees = meeting.get("attendees", [])
                    st.write("👥 **Attendees:**", ", ".join(attendees) if attendees else "None")
                
                company = meeting.get("company")
                if company and company != "Unknown":
                    if st.button(f"🔍 Generate Brief for {company}", key=f"btn_{idx}"):
                        with st.spinner(f"Gathering intelligence for {company}..."):
                            try:
                                brief_res = requests.get(f"{BACKEND_URL}/research/{company}", timeout=120)
                                if brief_res.status_code == 200:
                                    st.success(f"Brief generated for {company}!")
                                    data = brief_res.json()
                                    brief_raw = data.get("brief", "")
                                    try:
                                        clean_json = brief_raw.strip()
                                        if clean_json.startswith("```json"):
                                            clean_json = clean_json[7:]
                                        if clean_json.endswith("```"):
                                            clean_json = clean_json[:-3]
                                        brief_data = json.loads(clean_json.strip())
                                        
                                        st.markdown(f"### 📋 Overview: {company}")
                                        st.write(brief_data.get("company_summary", ""))
                                        
                                        if brief_data.get("recent_news"):
                                            st.markdown("#### 📰 Recent News")
                                            for item in brief_data["recent_news"]:
                                                st.markdown(f"- {item}")
                                                
                                        if brief_data.get("tech_signals"):
                                            st.markdown("#### ⚡ Tech Signals")
                                            st.write(brief_data["tech_signals"])
                                            
                                        if brief_data.get("pain_points"):
                                            st.markdown("#### 🎯 Pain Points")
                                            st.write(brief_data["pain_points"])
                                            
                                        if brief_data.get("talking_points"):
                                            st.markdown("#### 💡 Talking Points")
                                            for point in brief_data["talking_points"]:
                                                st.markdown(f"- {point}")
                                    except Exception:
                                        st.code(brief_raw)
                                else:
                                    st.error(f"Error generating brief ({brief_res.status_code}): {brief_res.text}")
                            except Exception as err:
                                st.error(f"Failed to connect to research endpoint: {err}")
                st.divider()
    else:
        st.error(f"Backend error ({response.status_code}): {response.text}")
except requests.exceptions.ConnectionError:
    st.warning(f"⚠️ Cannot connect to backend server at {BACKEND_URL}. Please ensure the backend is running.")