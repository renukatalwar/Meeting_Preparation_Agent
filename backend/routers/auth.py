from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
import urllib.parse
import os
import json

from config import (
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_REDIRECT_URI,
    FRONTEND_URL
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_oauth_flow():
    """
    Creates a Google OAuth 2.0 Web Application Flow instance.
    Uses environment variables GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET,
    or falls back to credentials.json file if present.
    """
    if GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET:
        client_config = {
            "web": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [GOOGLE_REDIRECT_URI]
            }
        }
        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri=GOOGLE_REDIRECT_URI
        )
    elif os.path.exists("credentials.json"):
        flow = Flow.from_client_secrets_file(
            "credentials.json",
            scopes=SCOPES,
            redirect_uri=GOOGLE_REDIRECT_URI
        )
    else:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth Client configuration missing. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables."
        )

    return flow


@router.get("/login")
def login():
    """
    Initiates Google OAuth Web Flow by redirecting user to Google's consent screen.
    """
    try:
        flow = get_oauth_flow()
        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent"
        )
        return RedirectResponse(url=authorization_url)
    except Exception as err:
        raise HTTPException(status_code=500, detail=str(err))


@router.get("/url")
def get_auth_url():
    """
    Returns the Google OAuth authorization URL for API clients / single-page apps.
    """
    try:
        flow = get_oauth_flow()
        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent"
        )
        return {"auth_url": authorization_url}
    except Exception as err:
        raise HTTPException(status_code=500, detail=str(err))


@router.get("/callback")
def auth_callback(code: str = None, state: str = None, error: str = None):
    """
    Handles Google OAuth redirect callback, exchanges authorization code for tokens,
    and redirects user back to Streamlit UI with the token.
    """
    if error:
        return RedirectResponse(url=f"{FRONTEND_URL}/?error={urllib.parse.quote(error)}")

    if not code:
        return RedirectResponse(url=f"{FRONTEND_URL}/?error=missing_code")

    try:
        flow = get_oauth_flow()
        # Fetch tokens using the code
        flow.fetch_token(code=code)
        credentials = flow.credentials
        token_json = credentials.to_json()
        encoded_token = urllib.parse.quote(token_json)

        return RedirectResponse(url=f"{FRONTEND_URL}/?token={encoded_token}")
    except Exception as err:
        print("[auth/callback] Error exchanging code for tokens:", err)
        return RedirectResponse(url=f"{FRONTEND_URL}/?error={urllib.parse.quote(str(err))}")
