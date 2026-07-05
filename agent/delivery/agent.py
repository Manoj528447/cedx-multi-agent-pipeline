import json
import os
import hashlib
from datetime import datetime
class DeliveryAgent:
    def __init__(self):
        os.makedirs("out/packages", exist_ok=True)
        os.makedirs("out/transcripts", exist_ok=True)
    def deliver(
        self,
        record,
        summary,
        approval_state,
        approval_history,
        trace_file,
    ):
        # ----------------------------------------
        # Create transcript
        # ----------------------------------------
        transcript = {
            "agent": "WorkerAgent",
            "response": summary,
        }
        transcript_file = f"out/transcripts/{record['id']}.json"
        with open(transcript_file, "w", encoding="utf-8") as f:
            json.dump(
                transcript,
                f,
                indent=4,
                ensure_ascii=False,
            )
        # ----------------------------------------
        # Create package
        # ----------------------------------------
        package = {
            "record_id": record["id"],
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "owner": record["owner"],
            "amount": record["amount"],
            "category": record["category"],
            "version": record["version"],
            "notes": record["notes"],
            "summary": summary,
            "approval": {
                "current_state": approval_state,
                "history": approval_history,
            },
            "trace": {
                "file": trace_file,
            },
            "transcript": {
                "file": transcript_file,
            },
        }
        filename = f"out/packages/{record['id']}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(
                package,
                f,
                indent=4,
                ensure_ascii=False,
            )
        # ----------------------------------------
        # Compute SHA256
        # ----------------------------------------
        with open(filename, "rb") as f:
            package_hash = hashlib.sha256(
                f.read()
            ).hexdigest()
        return {
            "path": filename,
            "sha256": f"sha256:{package_hash}",
            "package": package,
        }