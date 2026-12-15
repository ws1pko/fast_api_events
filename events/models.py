from sqlalchemy import Boolean, Column, Integer, String, DateTime, func
from auth.database import Base
import re
from sqlalchemy.orm import validates

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100), nullable=False)
    cover = Column(String(500), nullable=True)
    date = Column(DateTime, nullable=False)
    hall = Column(String(100), nullable=True)
    place = Column(String(255), nullable=False)
    title = Column(String(255), nullable=False)
    price_from = Column(Integer, nullable=False)