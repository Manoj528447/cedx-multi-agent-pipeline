from sqlalchemy import Column, DateTime, Float, JSON, String

from .database import Base


class RecordModel(Base):
    __tablename__ = "records"

    id = Column(String, primary_key=True)
    owner = Column(String)
    deadline = Column(DateTime)
    loan_amount = Column(Float)
    payload = Column(JSON)
    notes = Column(String)