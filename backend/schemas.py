from pydantic import BaseModel

class MeetingResponse(BaseModel):

    id:int
    title:str
    company:str
    meeting_time:str
    attendees:str

    summary:str|None=None
    news:str|None=None
    tech_stack:str|None=None
    pain_points:str|None=None
    talking_points:str|None=None

    class Config:
        from_attributes=True