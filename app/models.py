from sqlalchemy import Column, Integer, String, DateTime,ForeignKey
from datetime import datetime
from .database import Base
from datetime import datetime
from sqlalchemy.orm import relationship
import sys



class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    phone = Column(String, unique=True, index=True)
    stage = Column(String, default="new")  # new / contacted / qualified / closed
    lead_type = Column(String, default="cold")  # cold / warm / hot
    created_at = Column(DateTime, default=datetime.now)
    followup_count = Column(Integer, default=0)
    last_followup_sent = Column(DateTime, nullable=True)

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    content = Column(String)
    sender = Column(String)  # "user" or "bot"
    created_at = Column(DateTime, default=datetime.now)
    lead = relationship("Lead")

