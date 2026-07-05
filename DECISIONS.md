# Design Decisions

## 1. Multi-Agent Architecture

A multi-agent workflow was chosen instead of a single monolithic pipeline.

Benefits

- Clear separation of responsibilities
- Easier debugging
- Independent testing
- Better scalability

---

## 2. Approval State Machine

A state machine ensures invalid transitions cannot occur.

States

- Draft
- In Review
- Approved
- Changes Requested
- Delivered

Delivery is blocked unless approval succeeds.

---

## 3. Verification Layer

LLM outputs are never trusted directly.

Every generated summary is validated by the VerifierAgent before delivery.

This reduces hallucinations and improves reliability.

---

## 4. Prompt Guard

Prompt injection protection is executed before sending prompts to the language model.

Suspicious prompts are rejected immediately.

---

## 5. LLM Router

The WorkerAgent uses an LLM router.

Advantages

- Lower inference cost
- Better latency
- Automatic fallback to stronger models when required

---

## 6. SHA256 Hashing

SHA256 hashes are generated for

- Packages
- Delivered content
- Transcripts

This guarantees output integrity.

---

## 7. Exception Queue

Rejected records are never discarded.

Instead, they are placed into

```
out/exception_queue.json
```

allowing future inspection and reprocessing.

---

## 8. Audit Trail

Every agent execution is recorded.

Captured metadata includes

- timestamps
- model used
- latency
- retries
- token usage
- execution status

This provides complete traceability.

---

## 9. Version Handling

When multiple versions of the same record are detected, the latest version is processed while previous versions are marked with the `SUPERSEDED_VERSION` reason code.

This ensures only the most recent data is delivered while preserving audit history.

---

## 10. Technology Choices

| Technology | Reason |
|------------|--------|
| Python | Rapid backend development |
| SQLAlchemy | ORM and database abstraction |
| SQLite | Lightweight local storage |
| Ollama | Local LLM inference |
| SHA256 | Output integrity verification |
| JSON | Structured audit and package format |

---

## Future Improvements

- Parallel agent execution
- Human-in-the-loop approvals
- Vector database for retrieval
- Distributed processing
- Web dashboard for monitoring
- Real-time metrics and observability