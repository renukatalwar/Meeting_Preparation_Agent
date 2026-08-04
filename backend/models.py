from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from database import Base

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    company = Column(String)
    meeting_time = Column(String)
    attendees = Column(Text)

    summary = Column(Text)
    news = Column(Text)
    tech_stack = Column(Text)
    pain_points = Column(Text)
    talking_points = Column(Text)