import json
import os
from datetime import datetime
from typing import List


class AgentTrace:

    def __init__(self):
        self.spans: List[dict] = []

    def add(
        self,
        agent: str,
        model: str,
        prompt_version: str,
        tokens_in: int = 0,
        tokens_out: int = 0,
        latency_ms: int = 0,
        retries: int = 0,
        cost_usd: float = 0.0,
        status: str = "ok",
    ):

        # Allowed status values expected by the audit schema:
        # ok, retried, rejected, overruled, routed,
        # abstained, killed

        allowed_status = {
            "ok",
            "retried",
            "rejected",
            "overruled",
            "routed",
            "abstained",
            "killed",
        }

        status = status.lower()

        if status not in allowed_status:
            status = "ok"

        self.spans.append(
            {
                "ts": datetime.utcnow().isoformat() + "Z",
                "agent": agent,
                "model": model,
                "prompt_version": prompt_version,
                "tokens_in": tokens_in,
                "tokens_out": tokens_out,
                "latency_ms": latency_ms,
                "retries": retries,
                "cost_usd": round(cost_usd, 6),
                "status": status,
            }
        )

    def get_trace(self):
        return list(self.spans)

    def clear(self):
        self.spans.clear()

    def save(self, record_id: str):

        os.makedirs("out/traces", exist_ok=True)

        filename = f"out/traces/{record_id}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(
                list(self.spans),
                f,
                indent=4,
                ensure_ascii=False,
            )

        return filename