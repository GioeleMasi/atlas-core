# Engineering log

Technical milestones, evidence, limitations and next steps. Proposed capabilities are distinguished from implemented behavior.

## 001 — Memory foundation

**2026-12-28 · Implemented and manually verified**

- Established a local SQLite event-revision schema with a stable event key, start time, recording timestamp and source.
- Implemented schema initialization, parameterized insertion and deterministic latest-revision retrieval.
- Preserved previous records instead of destructively updating them.
- Verified persistence by closing and reopening the database in a new Python process.
- Confirmed missing records return `None` rather than a fabricated result.

**Decision:** choose SQLite for a minimal local implementation without a separate database server. Latest revisions are ordered by recording timestamp, with the row ID used as a tie-breaker. This is a prototype policy, not yet a general conflict-resolution system; timestamp normalization and source trust still need explicit validation.

## 002 — Local inference and initial evaluation

**2026-12-29 · Implemented and tested**

- Connected Python to Ollama via its local HTTP API using JSON.
- Enabled incremental response streaming and measured time to first non-empty response chunk (TTFT proxy) and end-to-end request time.
- Introduced an interactive command-line interface.
- Added two isolated, in-memory SQLite tests; both passed.
- Manually constructed a model prompt from the latest stored event revision.

### Observed failure: scheduling constraints

A synthetic interview was rescheduled from 09:00 to 11:00 UTC, with a fixed 60-minute commute. Python retrieved the latest revision and calculated 10:00 UTC as the latest departure time.

Qwen 3.5 9B initially abstained when given sufficient timing data, requesting locations instead. In a separate morning-planning experiment, it proposed a 40-minute commute despite the supplied 60-minute requirement and shortened a 30-minute preparation activity. It did identify the flexible gym session as a scheduling conflict.

**Engineering implication:** preserve model autonomy for proposals and qualitative judgment, while the core enforces explicit, measurable constraints. These observations are individual experiments, not a statistically representative evaluation or proof of a model-wide defect.

### Local performance observations

Environment: Apple M4 MacBook Air, 16 GB unified memory; Qwen 3.5 9B Q4_K_M through Ollama 0.40.26.

| Request | Observed time |
| --- | ---: |
| Cold four-token smoke test, total | 5.58 s |
| Cold model load | 4.81 s |
| Warm repeated smoke test, total (prompt cache used) | 0.29 s |
| Interactive greeting, TTFT proxy | 1.784 s |
| Interactive greeting, total | 3.538 s |

These are single observations from local development, not comparative benchmarks. Generation length and cache state affect latency.

## 003 — Context orchestration and validation

**Planned**

- Connect the memory API to the application flow automatically.
- Define structured model proposals and validate their format.
- Enforce timing and priority constraints independently of the model.
- Explore independent model-based review for qualitative errors; agreement between models is not proof of correctness.
- Compare Qwen and Gemma sequentially with identical test inputs and documented configuration, recording latency and failures.

### Current boundaries

The CLI does not yet retrieve memory automatically or maintain conversation history. Ollama is the only implemented provider adapter; the core's provider-neutral interface is still planned. No autonomous actions, production-ready validator or cross-model benchmark are implemented.
