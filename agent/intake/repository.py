from datetime import datetime

from database.database import SessionLocal
from database.models import RecordModel


class IntakeRepository:

    def save(self, record):

        db = SessionLocal()

        db_record = RecordModel(
            id=record["id"],
            owner=record["owner"],
            deadline=datetime.fromisoformat(record["deadline"]),
            loan_amount=record.get("loan_amount", record.get("amount")),
            payload=record.get("payload", {}),
            notes=record.get("notes"),
        )

        existing = (
          db.query(RecordModel)
          .filter(RecordModel.id == record["id"])
          .first()
        )

        if existing:
          db.delete(existing)
          db.commit()

        db.add(db_record)
        db.commit()
        db.close()