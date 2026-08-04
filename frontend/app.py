import sys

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

st.set_page_config(page_title="Meeting Intelligence Agent", page_icon="💼")
st.title("💼 Meeting Intelligence Agent")

BACKEND_URL = "https://meeting-preparation-agent-3qui.onrender.com"

try:
    response = requests.get(f"{BACKEND_URL}/meetings/sync", timeout=5)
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
                if company:
                    if st.button(f"🔍 Generate Brief for {company}", key=f"btn_{idx}"):
                        with st.spinner(f"Gathering intelligence for {company}..."):
                            try:
                                brief_res = requests.get(f"{BACKEND_URL}/research/{company}", timeout=120)
                                if brief_res.status_code == 200:
                                    st.success(f"Brief generated for {company}!")
                                    data = brief_res.json()
                                    brief_raw = data.get("brief", "")
                                    import json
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
        st.warning("⚠️ Cannot connect to backend server at http://127.0.0.1:8000. Make sure uvicorn backend is running: `python -m uvicorn app:app --reload --port 8000` inside `backend/` directory.")