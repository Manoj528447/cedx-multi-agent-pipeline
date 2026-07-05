from datetime import datetime


class ApprovalStateMachine:

    def __init__(self):

        self.state = "draft"
        self.history = []

        self._add(
            state="draft",
            actor="WorkerAgent",
        )

    def _add(
        self,
        state,
        actor,
        reason=None,
    ):

        self.history.append(
            {
                "state": state,
                "actor": actor,
                "ts": datetime.utcnow().isoformat() + "Z",
                "reason": reason,
            }
        )

        self.state = state

    def send_for_review(self):

        self._add(
            state="in_review",
            actor="WorkerAgent",
        )

    def approve(self):

        self._add(
            state="approved",
            actor="VerifierAgent",
        )

    def reject(self, reason):

        self._add(
            state="changes_requested",
            actor="VerifierAgent",
            reason=reason,
        )

    def block(self, reason):

        self._add(
            state="blocked",
            actor="System",
            reason=reason,
        )

    def deliver(self):

        self._add(
            state="delivered",
            actor="DeliveryAgent",
        )

    def can_deliver(self):

        return self.state == "approved"

    def current_state(self):

        return self.state

    def get_history(self):

        return self.history