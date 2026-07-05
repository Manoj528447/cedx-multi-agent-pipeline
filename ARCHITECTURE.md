# System Architecture

## Overview

The project follows a sequential multi-agent architecture.

```
                +----------------+
                |  IntakeAgent   |
                +----------------+
                        |
                        v
              +-------------------+
              | OrchestratorAgent |
              +-------------------+
                        |
        +---------------+--------------+
        |                              |
        v                              v
+----------------+             Reject Invalid
|  WorkerAgent   |
+----------------+
        |
        v
+----------------+
| VerifierAgent  |
+----------------+
        |
    Approved?
      /     \
     /       \
    No       Yes
    |          |
    v          v
Exception   DeliveryAgent
 Queue           |
                 v
          Package + Audit
```

---

# Components

## IntakeAgent

Responsibilities

- Load JSON feed
- Parse email files
- Parse PDFs
- Detect duplicate versions
- Store records

---

## OrchestratorAgent

Responsibilities

- Validate records
- Detect missing data
- Apply routing logic
- Apply amendment rules

---

## WorkerAgent

Responsibilities

- Generate summaries
- Prompt Guard validation
- LLM routing

---

## VerifierAgent

Responsibilities

- Detect hallucinations
- Compare summary with source
- Return APPROVED or REJECTED

---

## DeliveryAgent

Responsibilities

- Generate package
- Calculate SHA256
- Save transcript hash
- Write package

---

## Approval State Machine

```
Draft

↓

In Review

↓

Approved
or
Changes Requested

↓

Delivered
```

Delivery is only allowed after approval.

---

## Audit

Each record stores

- Approval trail
- Agent trace
- Transcript hash
- Delivered fields
- Package hash
- Reason codes

---

## Exception Queue

Rejected records are written to

```
out/exception_queue.json
```

with

- reason code
- reason class
- rejection reason

---

## Cost Tracking

The audit stores

- total cost
- average cost
- p95 latency
- projected cost