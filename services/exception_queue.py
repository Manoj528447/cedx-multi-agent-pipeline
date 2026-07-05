import json
import os


class ExceptionQueue:

    def __init__(self):

        self.records = []

        os.makedirs("out", exist_ok=True)

    def add(self, record, reason):

        self.records.append(
            {
                "record_id": str(record["id"]),
                "owner": record.get("owner"),
                "reason": reason,
            }
        )

    def save(self):

        filename = "out/exception_queue.json"

        with open(filename, "w") as f:
            json.dump(
                self.records,
                f,
                indent=4,
            )

        return filename