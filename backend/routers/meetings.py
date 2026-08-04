from fastapi import APIRouter, Query, Header, HTTPException
from typing import Optional

from services.calendar_service import get_today_meetings
from services.company_extractor import extract_company

router = APIRouter(
    prefix="/meetings",
    tags=["Meetings"]
)


@router.get("/sync")
def sync_calendar(
    token: Optional[str] = Query(None, description="JSON token string or encoded token from OAuth flow"),
    authorization: Optional[str] = Header(None, description="Bearer token header fallback")
):
    """
    Syncs today's calendar meetings for the authenticated user.
    Accepts token via query param 'token' or Authorization header.
    """
    token_data = token
    if not token_data and authorization:
        if authorization.startswith("Bearer "):
            token_data = authorization[7:]
        else:
            token_data = authorization

    if not token_data:
        raise HTTPException(
            status_code=401,
            detail="Google OAuth token required. Please log in with Google to sync meetings."
        )

    try:
        events = get_today_meetings(token_data=token_data)
    except ValueError as val_err:
        raise HTTPException(
            status_code=401,
            detail=str(val_err)
        )
    except Exception as err:
        raise HTTPException(
            status_code=500,
            detail=f"Error syncing calendar: {err}"
        )

    meetings = []
    for event in events:
        start_info = event.get("start", {})
        meetings.append({
            "title": event.get("summary", "Untitled Meeting"),
            "company": extract_company(event),
            "time": start_info.get("dateTime", start_info.get("date", "N/A")),
            "attendees": [
                a.get("email")
                for a in event.get("attendees", [])
                if a.get("email")
            ]
        })

    return meetings