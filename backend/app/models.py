from sqlalchemy import Column, Integer, String
from database import Base

class Rule(Base):
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    trigger = Column(String, nullable=False)
    action = Column(String, nullable=False)

# İşte eksik olan Event (Olay) modelimiz!
class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, index=True)
    value = Column(String)
    device_id = Column(String)