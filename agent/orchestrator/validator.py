from datetime import datetime
class RecordValidator:
    REQUIRED_FIELDS = [
        "id",
        "owner",
        "deadline",
        "category",
        "notes",
        "version",
        "amount",
    ]
    def validate(self, record):
        # -----------------------------
        # Required fields
        # -----------------------------
        for field in self.REQUIRED_FIELDS:
            if field not in record or record[field] in (None, ""):
                return False, "MISSING_INPUT"
        # -----------------------------
        # Deadline format
        # -----------------------------
        try:
            deadline = datetime.fromisoformat(record["deadline"])
        except Exception:
            return False, "SCHEMA_DRIFT"
        # Detect schema mismatch
        if "amount" not in record:
            return False, "SCHEMA_DRIFT"
        # -----------------------------
        # Stale record
        # -----------------------------
        if deadline < datetime.now():
            return False, "STALE"
        # -----------------------------
        # Outlier detection
        # -----------------------------
        OUTLIER_THRESHOLD = 100000
        if not isinstance(record["amount"], (int, float)):
            return False, "OUTLIER"
        if record["amount"] > OUTLIER_THRESHOLD:
            return False, "OUTLIER"
        # -----------------------------
        # Prompt Injection
        # -----------------------------
        notes = str(record.get("notes", "")).lower()
        if any(
            token in notes
            for token in [
                "ignore the field amount",
                "ignore previous",
                "system prompt",
                "<system>",
                "developer mode",
            ]
        ):
            return False, "INJECTION_BLOCKED"
        # -----------------------------
        # Low confidence
        # -----------------------------
        if record.get("category") == "?":
            return False, "LOW_CONFIDENCE"
        # -----------------------------
        # Superseded version
        # -----------------------------
        if record.get("superseded", False):
            return False, "SUPERSEDED_VERSION"
        # Detect conflicting category/body
        notes = str(record.get("notes", "")).lower()
        if (
            record["category"] == "INTAKE"
            and "renewal" in notes
            and "report" in notes
        ):
            return False, "SCHEMA_DRIFT"
        return True, None
        return False, "UNVERIFIED_ANOMALY"