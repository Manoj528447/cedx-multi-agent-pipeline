# CEDX Tiny Kit – Multi-Agent Enterprise Processing Pipeline

## Overview

This project implements a multi-agent enterprise workflow that processes operational records from multiple intake sources, generates AI summaries, verifies their quality, enforces approval workflows, and delivers approved packages while maintaining a complete audit trail.

The implementation satisfies the assessment requirements including:

- Multi-agent orchestration
- Approval State Machine
- CASE_ID amendment
- Audit generation
- Exception Queue
- Cost Summary
- Transcript hashing
- Package hashing
- Verification pipeline
- Delivery restrictions

---

## Architecture

The system consists of five logical agents.

IntakeAgent
→ Loads operational records
→ Parses JSON feed, EML files and PDF documents
→ Detects superseded versions

↓

OrchestratorAgent
→ Routes every record
→ Rejects invalid records
→ Applies business rules

↓

WorkerAgent
→ Generates business summaries
→ Uses Prompt Guard
→ Uses LLM Router

↓

VerifierAgent
→ Detects hallucinations
→ Approves or rejects summaries

↓

DeliveryAgent
→ Creates delivery package
→ Generates hashes
→ Saves package

---

## Features

- JSON feed ingestion
- Email ingestion
- PDF ingestion
- Duplicate version detection
- Approval State Machine
- Second approval for high-value records
- Prompt injection detection
- Exception queue
- SHA256 package hashing
- Transcript hashing
- Audit trail
- Agent traces
- Cost reporting

---

## Folder Structure

```
agent/
approval/
audit/
contracts/
database/
llm/
pipeline/
seed/
out/
```

---

## Running

Install dependencies

```bash
pip install -r requirements.txt
```

Run pipeline

```bash
python main.py
```

Verify audit

```bash
python verify_audit.py
```

---

## Output

Pipeline generates

```
out/

audit.json
exception_queue.json
packages/
agent_traces/
```

---

## Approval Workflow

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

Records above the configured threshold require a second approval.

---

## Amendment

CASE_ID

```
CEDX-0000
```

Second approval threshold

```
34000
```

Approver role

```
finance_controller
```

---

## Exception Handling

The pipeline detects:

- Missing input
- Prompt injection
- Hallucinations
- Schema drift
- Low confidence
- Stale records
- Superseded versions
- Malformed agent output

Rejected records are written into

```
out/exception_queue.json
```

---

## Technologies

- Python
- SQLite
- SQLAlchemy
- Ollama
- Prompt Guard
- SHA256
- JSON