from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

import datetime
import json

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_calendar_service(token_data=None):
    """
    Constructs Google Calendar API service strictly using user OAuth 2.0 Web token data.
    Raises ValueError if OAuth token is missing, invalid, or expired.
    """
    if not token_data:
        raise ValueError("OAuth authentication required. Please connect your Google Calendar account.")

    if isinstance(token_data, str):
        try:
            token_info = json.loads(token_data)
        except Exception:
            raise ValueError("Invalid OAuth token format.")
    elif isinstance(token_data, dict):
        token_info = token_data
    else:
        raise ValueError("Invalid OAuth token payload.")

    if not token_info:
        raise ValueError("OAuth token is empty.")

    try:
        creds = Credentials.from_authorized_user_info(token_info, SCOPES)
    except Exception as e:
        print("[calendar_service] Invalid user credentials:", e)
        raise ValueError(f"Invalid Google OAuth credentials: {e}")

    # Refresh token if expired
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception as e:
            print("[calendar_service] Error refreshing credentials:", e)
            raise ValueError(f"Google OAuth token expired and refresh failed: {e}")

    if not creds or not creds.valid:
        raise ValueError("Google OAuth credentials are no longer valid. Please log in again.")

    return build("calendar", "v3", credentials=creds)



def get_today_meetings(token_data=None):
    service = get_calendar_service(token_data=token_data)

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
        raise RuntimeError(f"Google Calendar API call failed: {e}")