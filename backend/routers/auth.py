from fastapi import APIRouter, HTTPException, Request, Query
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
import urllib.parse
import os
import json
import base64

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


def resolve_redirect_uri(request: Request = None) -> str:
    """
    Dynamically determines the OAuth redirect URI:
    1. GOOGLE_REDIRECT_URI environment variable if set.
    2. Derived from the incoming HTTP request (supports local dev and reverse proxies like Render).
    3. Derived from RENDER_EXTERNAL_URL if running on Render.
    4. Fallback to local default.
    Guarantees the path always ends in '/auth/callback' without whitespace/newlines.
    """
    uri = (GOOGLE_REDIRECT_URI or "").strip()

    if not uri:
        if request:
            proto = request.headers.get("x-forwarded-proto", request.url.scheme)
            host = request.headers.get("x-forwarded-host", request.headers.get("host", request.url.netloc))
            uri = f"{proto}://{host}"
        elif os.getenv("RENDER_EXTERNAL_URL"):
            uri = os.getenv("RENDER_EXTERNAL_URL")
        else:
            uri = "http://localhost:8000"

    uri = uri.strip().rstrip("/")
    if not uri.endswith("/auth/callback"):
        uri = f"{uri}/auth/callback"

    return uri




def resolve_frontend_url(request: Request = None) -> str:
    if FRONTEND_URL:
        return FRONTEND_URL.rstrip("/")
    return "http://localhost:8501"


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


def get_oauth_flow(redirect_uri: str):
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
                "redirect_uris": [redirect_uri]
            }
        }
        flow = Flow.from_client_config(
            client_config,
            scopes=SCOPES,
            redirect_uri=redirect_uri
        )
    elif creds_file:
        flow = Flow.from_client_secrets_file(
            creds_file,
            scopes=SCOPES,
            redirect_uri=redirect_uri
        )
    else:
        raise HTTPException(
            status_code=500,
            detail="Google OAuth Client configuration missing. Please set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables."
        )

    flow.autogenerate_code_verifier = False
    return flow


@router.get("/login")
def login(request: Request, frontend_url: str = Query(None)):
    try:
        redirect_uri = resolve_redirect_uri(request)
        flow = get_oauth_flow(redirect_uri=redirect_uri)
        
        target_frontend = frontend_url or resolve_frontend_url(request)
        state_data = json.dumps({"frontend_url": target_frontend})
        state_param = base64.urlsafe_b64encode(state_data.encode()).decode()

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
def get_auth_url(request: Request, frontend_url: str = Query(None)):
    try:
        redirect_uri = resolve_redirect_uri(request)
        flow = get_oauth_flow(redirect_uri=redirect_uri)
        
        target_frontend = frontend_url or resolve_frontend_url(request)
        state_data = json.dumps({"frontend_url": target_frontend})
        state_param = base64.urlsafe_b64encode(state_data.encode()).decode()

        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
            state=state_param
        )
        return {"auth_url": authorization_url, "redirect_uri": redirect_uri}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise err
        raise HTTPException(status_code=500, detail=str(err))


@router.get("/callback")
def auth_callback(request: Request, code: str = None, state: str = None, error: str = None):
    redirect_frontend = resolve_frontend_url(request)
    if state:
        try:
            decoded_state = json.loads(base64.urlsafe_b64decode(state.encode()).decode())
            if decoded_state.get("frontend_url"):
                redirect_frontend = decoded_state["frontend_url"].rstrip("/")
        except Exception:
            pass

    if error:
        return RedirectResponse(url=f"{redirect_frontend}/?error={urllib.parse.quote(error)}")

    if not code:
        return RedirectResponse(url=f"{redirect_frontend}/?error=missing_code")

    try:
        redirect_uri = resolve_redirect_uri(request)
        flow = get_oauth_flow(redirect_uri=redirect_uri)
        flow.fetch_token(code=code)
        credentials = flow.credentials
        token_json = credentials.to_json()
        encoded_token = urllib.parse.quote(token_json)

        return RedirectResponse(url=f"{redirect_frontend}/?token={encoded_token}")
    except Exception as err:
        print("[auth/callback] Error exchanging code for tokens:", err)
        return RedirectResponse(url=f"{redirect_frontend}/?error={urllib.parse.quote(str(err))}")

