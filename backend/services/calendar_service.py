from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

import datetime
import json
import os

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def find_file(filename):
    candidates = [
        filename,
        os.path.join("backend", filename),
        os.path.join(os.path.dirname(__file__), "..", filename),
        os.path.join(os.path.dirname(__file__), "..", "..", "backend", filename),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return os.path.abspath(candidate)
    return None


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
    token_file = find_file("token.json")
    if not creds and token_file:
        try:
            creds = Credentials.from_authorized_user_file(token_file, SCOPES)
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
    creds_file = find_file("credentials.json")
    if not creds and creds_file:
        try:
            flow = InstalledAppFlow.from_client_secrets_file(creds_file, SCOPES)
            creds = flow.run_local_server(port=0)
            save_path = token_file or os.path.join(os.path.dirname(creds_file), "token.json")
            with open(save_path, "w") as tf:
                tf.write(creds.to_json())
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