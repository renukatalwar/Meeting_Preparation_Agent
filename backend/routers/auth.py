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


def find_credentials_file():
    candidates = [
        "credentials.json",
        "backend/credentials.json",
        os.path.join(os.path.dirname(__file__), "..", "credentials.json"),
        os.path.join(os.path.dirname(__file__), "..", "..", "backend", "credentials.json"),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return os.path.abspath(candidate)
    return None


def get_oauth_flow():
    """
    Creates a Google OAuth 2.0 Web Application Flow instance.
    Uses environment variables GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET,
    or extracts client credentials from credentials.json file if present.
    """
    client_id = GOOGLE_CLIENT_ID
    client_secret = GOOGLE_CLIENT_SECRET

    creds_file = find_credentials_file()

    if not (client_id and client_secret) and creds_file:
        try:
            with open(creds_file, "r") as f:
                data = json.load(f)
                info = data.get("web") or data.get("installed") or {}
                client_id = info.get("client_id")
                client_secret = info.get("client_secret")
        except Exception as e:
            print("[auth] Error parsing credentials file:", e)

    if client_id and client_secret and client_id != "YOUR_CLIENT_ID.apps.googleusercontent.com":
        client_config = {
            "web": {
                "client_id": client_id,
                "client_secret": client_secret,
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
    elif creds_file:
        flow = Flow.from_client_secrets_file(
            creds_file,
            scopes=SCOPES,
            redirect_uri=GOOGLE_REDIRECT_URI
        )
    else:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth Client configuration missing. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables (or place credentials.json in backend/)."
        )

    # Disable PKCE code verifier requirement for stateless HTTP web requests across redirect cycles
    flow.autogenerate_code_verifier = False
    return flow



@router.get("/login")
def login(redirect_url: str = None):
    """
    Initiates Google OAuth Web Flow by redirecting user to Google's consent screen.
    Passes target frontend URL in OAuth 'state' parameter if provided.
    """
    try:
        flow = get_oauth_flow()
        state_param = redirect_url if redirect_url else FRONTEND_URL
        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=state_param
        )
        return RedirectResponse(url=authorization_url)
    except Exception as err:
        if isinstance(err, HTTPException):
            raise err
        raise HTTPException(status_code=500, detail=str(err))


@router.get("/url")
def get_auth_url(redirect_url: str = None):
    """
    Returns the Google OAuth authorization URL for API clients / single-page apps.
    """
    try:
        flow = get_oauth_flow()
        state_param = redirect_url if redirect_url else FRONTEND_URL
        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=state_param
        )
        return {"auth_url": authorization_url}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise err
        raise HTTPException(status_code=500, detail=str(err))


@router.get("/callback")
def auth_callback(code: str = None, state: str = None, error: str = None):
    """
    Handles Google OAuth redirect callback, exchanges authorization code for tokens,
    and redirects user back to Streamlit UI with the token.
    """
    target_frontend = FRONTEND_URL
    if state and (state.startswith("http://") or state.startswith("https://")):
        target_frontend = state.rstrip("/")

    if error:
        return RedirectResponse(url=f"{target_frontend}/?error={urllib.parse.quote(error)}")

    if not code:
        return RedirectResponse(url=f"{target_frontend}/?error=missing_code")

    try:
        flow = get_oauth_flow()
        # Fetch tokens using the authorization code
        flow.fetch_token(code=code)
        credentials = flow.credentials
        token_json = credentials.to_json()
        encoded_token = urllib.parse.quote(token_json)

        return RedirectResponse(url=f"{target_frontend}/?token={encoded_token}")
    except Exception as err:
        print("[auth/callback] Error exchanging code for tokens:", err)
        return RedirectResponse(url=f"{target_frontend}/?error={urllib.parse.quote(str(err))}")
