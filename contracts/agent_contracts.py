from pydantic import BaseModel

from .record import Record


class IntakeOutput(BaseModel):
    record: Record


class WorkerOutput(BaseModel):
    summary: str
    recommendation: str
    confidence: float


class VerificationOutput(BaseModel):
    approved: bool
    reason: str