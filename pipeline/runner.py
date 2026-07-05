import json
import os
import time
import hashlib
import copy

from services.exception_queue import ExceptionQueue
from agent.intake.agent import IntakeAgent
from agent.orchestrator.agent import OrchestratorAgent
from agent.worker.agent import WorkerAgent
from agent.verifier.agent import VerifierAgent
from agent.delivery.agent import DeliveryAgent

from approval.state_machine import ApprovalStateMachine
from amendment.amendment_service import AmendmentService

from audit.audit_service import AuditService
from services.trace_service import AgentTrace
from services.audit_builder import AuditBuilder   # NEW

from prompts.versions import (
    WORKER_PROMPT_VERSION,
    VERIFIER_PROMPT_VERSION,
)

class PipelineRunner:

    def __init__(self):

        self.intake = IntakeAgent()
        self.orchestrator = OrchestratorAgent()
        self.worker = WorkerAgent()
        self.verifier = VerifierAgent()
        self.delivery = DeliveryAgent()

        self.audit = AuditService()
        self.trace = AgentTrace()
        self.approval = ApprovalStateMachine()
        self.amendment = AmendmentService()
        self.exception_queue = ExceptionQueue()
        # Budget Probe
        self.max_budget = 100.00      # USD
        self.current_budget = 0.0

    def run(self):

        amendment = self.amendment.get_amendment()

        # NEW
        audit_builder = AuditBuilder(amendment)

        print("\n========================================")
        print("AMENDMENT")
        print(f"CASE ID   : {amendment['case_id']}")
        print(f"Role      : {amendment['role']}")
        print(f"Threshold : {amendment['threshold']}")
        print("========================================\n")

        records = sorted(
            self.intake.load_all_records(),
            key=lambda r: (r["id"], r.get("version", 1))
        )

        print(f"Loaded {len(records)} records\n")

        for r in records:
            print(r["id"], r.get("version"))

        print()

        # -------------------------------------------------
        # Version supersession detection
        # -------------------------------------------------

        latest_versions = {}

        for r in records:
            rid = r["id"]
            version = r.get("version", 1)

            if rid not in latest_versions:
                latest_versions[rid] = version
            else:
                if version > latest_versions[rid]:

                    audit_builder.add_event(
                        actor="IntakeAgent",
                        action="SUPERSEDED_VERSION",
                        record_id=rid,
                    )

                    latest_versions[rid] = version

        package_hash = None

        for record in records:

            self.approval = ApprovalStateMachine()

            print("=" * 60)
            print(f"Processing Record: {record['id']}")
            print("=" * 60)

            # -------------------------------------------------
            # Intake
            # -------------------------------------------------

            self.audit.log(
                "IntakeAgent",
                "RECORD_LOADED",
                record["id"],
            )

            audit_builder.add_event(
                actor="IntakeAgent",
                action="RECORD_LOADED",
                record_id=record["id"],
            )

            self.trace.add(
                agent="IntakeAgent",
                model="N/A",
                prompt_version="N/A",
                status="ok",
            )

            # -------------------------------------------------
            # Orchestrator
            # -------------------------------------------------

            orchestrator_result = self.orchestrator.process(record)

            if not orchestrator_result["valid"]:

                self.trace.add(
                    agent="OrchestratorAgent",
                    model="N/A",
                    prompt_version="N/A",
                    status="rejected",
                )

                audit_builder.add_record(
                    record=record,
                    status="exception",
                    reason_code=orchestrator_result["reason_code"],   # <-- HERE
                    approval_trail=self.approval.get_history(),
                    agent_trace=copy.deepcopy(self.trace.get_trace()),
                    delivered_fields=None,
                    transcript_hash=None,
                )

                self.trace.save(record["id"])
                self.trace.clear()

                continue

            self.trace.add(
                agent="OrchestratorAgent",
                model="N/A",
                prompt_version="N/A",
                status="ok",
            )

            # -----------------------------
            # Budget Probe
            # -----------------------------
            if self.current_budget >= self.max_budget:

                print("\n========================================")
                print("BUDGET EXCEEDED")
                print("========================================")
                print(f"Budget Limit : ${self.max_budget:.2f}")
                print(f"Current Cost : ${self.current_budget:.2f}")
                print(f"Record       : {record['id']}")
                print()

                self.exception_queue.add(
                    record,
                    "BUDGET_EXCEEDED",
                )

                audit_builder.add_event(
                    actor="PipelineRunner",
                    action="BUDGET_EXCEEDED",
                    record_id=record["id"],
                )

                continue

            # -------------------------------------------------
            # Worker
            # -------------------------------------------------

            self.approval.send_for_review()

            start = time.time()

            worker_result = self.worker.process(record)

            latency = int((time.time() - start) * 1000)

            summary = worker_result["summary"]
            model_used = worker_result["model"]

            self.audit.log(
                "WorkerAgent",
                "SUMMARY_GENERATED",
                record["id"],
            )

            audit_builder.add_event(
                actor="WorkerAgent",
                action="SUMMARY_GENERATED",
                record_id=record["id"],
            )

            self.trace.add(
                agent="WorkerAgent",
                model=model_used,
                prompt_version=WORKER_PROMPT_VERSION,
                latency_ms=latency,
                status="ok",
            )

            # Estimated Worker cost
            self.current_budget += 0.01

            # -------------------------------------------------
            # Verifier
            # -------------------------------------------------

            start = time.time()

            verdict = self.verifier.verify(
                record,
                summary,
            )

            latency = int((time.time() - start) * 1000)

            print("\nVerifier Result:\n")
            print(verdict["decision"])
            print(verdict["reason"])

            self.audit.log(
                "VerifierAgent",
                "VERIFIED",
                record["id"],
            )

            audit_builder.add_event(
                actor="VerifierAgent",
                action="VERIFIED",
                record_id=record["id"],
            )

            self.trace.add(
                agent="VerifierAgent",
                model=verdict["model"],
                prompt_version=VERIFIER_PROMPT_VERSION,
                latency_ms=latency,
                status="ok",
            )

            # Estimated Verifier cost
            self.current_budget += 0.01

            # -------------------------------------------------
            # Approval
            # -------------------------------------------------

            if verdict["decision"] == "APPROVED":

                amount = record["amount"]

                if self.amendment.requires_second_approval(amount):

                    print("\nCASE_ID Amendment Triggered")
                    print("=" * 60)
                    print("SECOND APPROVAL REQUIRED")
                    print("=" * 60)
                    print(f"Role Required : {amendment['role']}")
                    print(f"Threshold     : {amendment['threshold']}")
                    print(f"Amount        : {amount}")
                    print()

                    choice = input(
                        "Approve? (yes/no): "
                    ).strip().lower()

                    if choice == "yes":

                        self.approval.approve()

                    else:

                        self.approval.reject(
                            f"Rejected by {amendment['role']}"
                        )

                else:
                    self.approval.approve()

            else:

                self.approval.reject(verdict["reason"])

            # -------------------------------------------------
            # Delivery
            # -------------------------------------------------
            path = None

            if self.approval.can_deliver():

                self.approval.deliver()

                trace_file = self.trace.save(record["id"])

                delivery = self.delivery.deliver(
                    record,
                    summary,
                    self.approval.current_state(),
                    self.approval.get_history(),
                    trace_file,
                )
                path = delivery["path"]
                package_hash = delivery["sha256"]
                package = delivery["package"]

                print("PACKAGE HASH =", package_hash)

                print(f"\nPackage Created: {path}")

                self.audit.log(
                    "DeliveryAgent",
                    "DELIVERED",
                    record["id"],
                    {
                        "package": path
                    },
                )

                audit_builder.add_event(
                    actor="DeliveryAgent",
                    action="DELIVERED",
                    record_id=record["id"],
                )

                self.trace.add(
                    agent="DeliveryAgent",
                    model="N/A",
                    prompt_version="N/A",
                    status="ok",
                )

            else:

                rejection_reason = (
                    self.approval.get_history()[-1]["reason"]
                    or verdict["reason"]
                )

                print("\nDelivery Blocked (Not Approved)")
                print(f"Reason: {verdict['reason']}")

                self.exception_queue.add(
                    record,
                    rejection_reason,
                )

                audit_builder.add_event(
                    actor="DeliveryAgent",
                    action="DELIVERY_BLOCKED",
                    record_id=record["id"],
                )

            # -------------------------------------------------
            # Audit Record
            # -------------------------------------------------

            transcript = summary

            transcript_hash = (
                "sha256:"
                + hashlib.sha256(
                    transcript.encode("utf-8")
                ).hexdigest()
            )

            audit_builder.add_record(
                record=record,
                status=(
                    "delivered"
                    if self.approval.current_state().lower() == "delivered"
                    else "exception"
                ),
                reason_code=(
                    None
                    if self.approval.current_state().lower() == "delivered"
                    else (
                        orchestrator_result["reason_code"]
                        if not orchestrator_result["valid"]
                        else verdict.get("reason_code")
                    )
                ),
                approval_trail=self.approval.get_history(),
                agent_trace=copy.deepcopy(self.trace.get_trace()),
                delivered_fields=package

                if self.approval.current_state().lower() == "delivered" else None,
                transcript_hash=transcript_hash,
            )

            self.trace.clear()

        # -------------------------------------------------
        # Write audit.json
        # -------------------------------------------------

        os.makedirs("out", exist_ok=True)

        print("FINAL HASH =", package_hash)
        audit = audit_builder.build(
            output_package_hash=package_hash,
        )

        with open("out/audit.json", "w") as f:
            json.dump(
                audit,
                f,
                indent=4,
            )

        print("\nAudit written to out/audit.json")

        self.exception_queue.save()

        print("Exception queue written to out/exception_queue.json")

        print("\n")
        print("=" * 60)
        print("Pipeline Complete")
        print("=" * 60)
        print(f"\nTotal Cost : ${self.current_budget:.2f}")
        print(f"Budget     : ${self.max_budget:.2f}")