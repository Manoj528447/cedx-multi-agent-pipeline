from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class Record(BaseModel):
    id: str
    owner: str
    deadline: datetime
    loan_amount: float
    payload: dict
    notes: Optional[str] = None