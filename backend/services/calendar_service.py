from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

import datetime
import json
import os

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_calendar_service(token_data=None):
    """
    Constructs Google Calendar API service using provided token data (dict/JSON str)
    or falls back to local token.json/credentials.json for local desktop development.
    """
    creds = None

    # 1. If explicit token_data passed (from OAuth Web Flow)
    if token_data:
        if isinstance(token_data, str):
            try:
                token_info = json.loads(token_data)
            except Exception:
                token_info = {}
        elif isinstance(token_data, dict):
            token_info = token_data
        else:
            token_info = {}

        if token_info:
            creds = Credentials.from_authorized_user_info(token_info, SCOPES)

    # 2. Fallback for local desktop development using file token.json
    if not creds and os.path.exists("token.json"):
        try:
            creds = Credentials.from_authorized_user_file("token.json", SCOPES)
        except Exception as e:
            print("[calendar_service] Error loading token.json:", e)
            creds = None

    # Check validity / refresh token if expired
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as e:
            print("[calendar_service] Error refreshing credentials:", e)
            creds = None

    # 3. Fallback for local desktop dev with installed app flow if credentials.json exists locally
    if not creds and os.path.exists("credentials.json"):
        try:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
            with open("token.json", "w") as token_file:
                token_file.write(creds.to_json())
        except Exception as e:
            print("[calendar_service] InstalledAppFlow failed:", e)

    if not creds:
        return None

    return build("calendar", "v3", credentials=creds)


def get_today_meetings(token_data=None):
    service = get_calendar_service(token_data=token_data)
    if not service:
        return []

    now = datetime.datetime.utcnow().isoformat() + "Z"
    tomorrow = (
        datetime.datetime.utcnow() + datetime.timedelta(days=1)
    ).isoformat() + "Z"

    try:
        events = (
            service.events()
            .list(
                calendarId="primary",
                timeMin=now,
                timeMax=tomorrow,
                singleEvents=True,
                orderBy="startTime"
            )
            .execute()
        )
        return events.get("items", [])
    except Exception as e:
        print("[calendar_service] Error fetching calendar events:", e)
        return []