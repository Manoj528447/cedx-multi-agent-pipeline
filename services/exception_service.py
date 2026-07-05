import json
import os


class ExceptionService:

    def __init__(self):

        os.makedirs("out/exceptions", exist_ok=True)

    def add(self, record_id: str, reason: str, payload: dict):

        with open(
            f"out/exceptions/{record_id}.json",
            "w",
        ) as f:

            json.dump(
                {
                    "record_id": record_id,
                    "reason": reason,
                    "payload": payload,
                },
                f,
                indent=4,
            )