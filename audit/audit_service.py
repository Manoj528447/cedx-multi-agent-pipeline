import json
import os
from datetime import datetime


class AuditService:

    def __init__(self):
        os.makedirs("out/audit", exist_ok=True)
        self.file = "out/audit/audit_log.jsonl"

    def log(self, agent, event, record_id, details=None):

        entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "event": event,
            "record_id": record_id,
            "details": details or {}
        }

        with open(self.file, "a") as f:
            f.write(json.dumps(entry) + "\n")