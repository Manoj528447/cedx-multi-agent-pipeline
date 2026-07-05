import hashlib
import os


ROLES = [
    "risk_officer",
    "legal_counsel",
    "compliance",
    "finance_controller",
]


class AmendmentService:

    def __init__(self):

        self.case_id = os.getenv(
            "CASE_ID",
            "CEDX-0000",
        )

        h = hashlib.sha256(
            self.case_id.encode()
        ).hexdigest()

        self.role = ROLES[int(h[0], 16) % 4]

        self.threshold = (
            10000
            + (int(h[1:3], 16) % 50) * 1000
        )

    def get_amendment(self):

        return {
            "case_id": self.case_id,
            "role": self.role,
            "threshold": self.threshold,
        }

    def requires_second_approval(
        self,
        amount,
    ):

        return amount >= self.threshold