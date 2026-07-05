import json
import hashlib
from datetime import datetime


class AuditBuilder:

    def __init__(self, amendment):

        self.amendment = amendment

        self.records = []
        self.events = []

        self.seq = 0

    # -------------------------------------------------
    # Event Log
    # -------------------------------------------------

    def add_event(
        self,
        actor,
        action,
        record_id=None,
    ):

        self.events.append(
            {
                "seq": self.seq,
                "ts": datetime.utcnow().isoformat() + "Z",
                "actor": actor,
                "action": action,
                "record_id": str(record_id) if record_id else None,
            }
        )

        self.seq += 1

    # -------------------------------------------------
    # Record
    # -------------------------------------------------

    def add_record(
        self,
        record,
        status,
        reason_code,
        approval_trail,
        agent_trace,
        delivered_fields=None,
        transcript_hash=None,
    ):

        delivered_hash = None

        if delivered_fields:

            delivered_hash = "sha256:" + hashlib.sha256(
                json.dumps(
                    delivered_fields,
                    sort_keys=True,
                ).encode()
            ).hexdigest()

        self.records.append(
            {
                "id": str(record["id"]),
                "source_format": "feed",
                "status": status,
                "reason_code": reason_code,
                "reason_class": "A" if reason_code is not None else None,
                "approval_trail": approval_trail,
                "agent_trace": agent_trace,
                "delivered_fields": delivered_fields,
                "delivered_fields_hash": delivered_hash,
                "transcript_hash": (
                     transcript_hash
                     if transcript_hash
                     else None
                 ),
            }
        )

    # -------------------------------------------------
    # Build audit.json
    # -------------------------------------------------

    def build(
        self,
        output_package_hash,
    ):

        total_cost = 0
        total_latency = []

        for record in self.records:

            for span in record["agent_trace"]:

                total_cost += span.get(
                    "cost_usd",
                    0,
                )

                latency = span.get(
                    "latency_ms",
                    0,
                )

                if latency:
                    total_latency.append(latency)

        avg_cost = 0

        if self.records:
            avg_cost = total_cost / len(self.records)

        if total_latency:
            total_latency.sort()
            index = max(0, int(len(total_latency) * 0.95) - 1)
            p95 = total_latency[index]
        else:
            p95 = 0

        audit = {

            "case_id": self.amendment["case_id"],

            "pipeline_version": "1.0.0",

            "generated_at": datetime.utcnow().isoformat() + "Z",

            "seed_dir": "seed",

            "amendment": {

                "role": self.amendment["role"],

                "threshold": self.amendment["threshold"],
            },

            "agents": [
                {
                    "name": "IntakeAgent",
                    "role": "intake",
                    "models": [],
                    "can_call": ["OrchestratorAgent"],
                },
                {
                    "name": "OrchestratorAgent",
                    "role": "orchestrator",
                    "models": [],
                    "can_call": [
                        "WorkerAgent",
                        "VerifierAgent",
                        "DeliveryAgent",
                    ],
                },
                {
                    "name": "WorkerAgent",
                    "role": "worker",
                    "models": ["gpt-4.1-mini"],
                    "can_call": [],
                },
                {
                    "name": "VerifierAgent",
                    "role": "verifier",
                    "models": ["phi3:latest"],
                    "can_call": [],
                },
                {
                    "name": "DeliveryAgent",
                    "role": "delivery",
                    "models": [],
                    "can_call": [],
                },
            ],

            "cost": {

                "total_usd": round(
                    total_cost,
                    6,
                ),

                "avg_usd_per_record": round(
                    avg_cost,
                    6,
                ),

                "p95_latency_ms": p95,

                "records": len(self.records),

                "projected_usd_per_10k": round(
                    avg_cost * 10000,
                    2,
                ),
            },

            "output_package_hash": (
                output_package_hash
                if output_package_hash
                else "sha256:unknown"
            ),

            "records": self.records,

            "events": self.events,
        }

        return audit