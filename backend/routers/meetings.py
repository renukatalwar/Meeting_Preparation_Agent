from fastapi import APIRouter

from services.calendar_service import get_today_meetings
from services.company_extractor import extract_company

router = APIRouter(
    prefix="/meetings",
    tags=["Meetings"]
)


@router.get("/sync")
def sync_calendar():

    events = get_today_meetings()

    meetings = []

    for event in events:

        meetings.append({

            "title": event.get("summary"),

            "company": extract_company(event),

            "time": event["start"].get(
                "dateTime",
                event["start"].get("date")
            ),

            "attendees": [
                a.get("email")
                for a in event.get("attendees", [])
            ]

        })

    return meetings