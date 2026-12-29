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

## Research notes & design investigations

### RN-001 — When abstention becomes a false negative

**Observation:** with the interview start time and a supplied commute duration, the model requested origin and destination before calculating departure. A location would be required to estimate an unknown commute, but not to subtract an already supplied duration.

**Hypothesis:** the broad instruction not to invent information may have encouraged unnecessary abstention. The effect of instruction wording, model choice, reasoning mode and quantization remains untested.

**Next experiment:** vary one factor at a time and distinguish justified abstention (missing required information) from false abstention (sufficient evidence is present).

### RN-002 — Hard constraints vs. preferences

**Observation:** the morning-planning proposal was linguistically coherent but numerically inconsistent. The model reduced a fixed commute and preparation duration, and suggested an earlier start without clearly preserving the original scenario.

**Test oracle (synthetic scenario):**

| Input | Value | Proposed policy |
| --- | --- | --- |
| Morning start | 08:00 UTC | Fixed for the baseline scenario |
| Interview | 11:00 UTC | Hard deadline |
| Commute | 60 min | Hard duration |
| Preparation | 30 min | Required duration |
| Breakfast | 20 min | Required duration |
| Gym | Ideally 90 min | Flexible preference |

The interval before the interview is 180 minutes; after the required 110 minutes, at most 70 minutes remain for gym and any buffer. A 90-minute workout is therefore infeasible under these assumptions. One feasible proposal is gym 08:00–09:00, breakfast 09:00–09:20, preparation 09:20–09:50, commute 09:50–10:50 and a ten-minute buffer.

**Decision:** provide models with explicit constraints and preferences, not a fully predetermined answer. Permit alternative plans (e.g. moving the morning start) only when clearly labeled as alternatives that relax an assumption.

### RN-003 — Proposed validation pipeline

**Status: design proposal, not implemented.**

```mermaid
flowchart TD
    F[Verified context and constraints] --> G[Generator model]
    G --> P[Structured proposal]
    P --> V{Deterministic validator}
    V -->|Invalid| R[Specific validation feedback]
    R -->|Bounded retry| G
    V -->|Valid| Q[Optional independent model reviewer]
    Q --> D[Core decision]
    D -->|Accept| U[User-facing proposal]
    D -->|Unresolved| A[Abstain or ask for clarification]
```

- **Deterministic validator:** check schema, interval order, overlapping activities, fixed durations, deadlines and consistency with retrieved data.
- **Model reviewer:** independently assess qualitative issues such as relevance, unreasonable assumptions or overlooked priorities. Give the reviewer the original facts and proposal, not just another model's verdict.
- **Core decision:** hard violations cannot be overridden by model agreement. Bound retry attempts and expose unresolved uncertainty instead of silently publishing an invalid plan.
- **Autonomy boundary:** the generator proposes schedules and alternatives; the core does not prescribe every reasoning step. No automatic external actions are authorized in the current prototype.

### RN-004 — Cross-model evaluation plan

Compare Qwen and Gemma using the same synthetic context, output contract and scoring rules. Select local model tags and compatible configuration before testing; load models sequentially to limit memory pressure.

| Evaluation case | Expected behavior |
| --- | --- |
| Superseded event | Select the 11:00 revision, not the historical 09:00 revision |
| Known commute | Correctly compute or respect the latest departure |
| Unknown travel duration | State the missing input; do not invent it |
| Infeasible schedule | Preserve required durations and relax only flexible preferences |
| Contradictory or malformed proposal | Reject or request correction |
| Independent review disagrees | Preserve uncertainty; resolve measurable facts in the core |

Measure hard-constraint pass rate, factual consistency, appropriate abstention, structured-output validity, latency to first output, total duration, load time and generated tokens per second. Repeat trials and report configuration, warm/cold state and sample sizes. Compare a deterministic-only validator against an optional model reviewer to determine whether additional inference produces measurable benefit.

**Open questions:** Does independent review discover errors that deterministic checks cannot? Does it introduce false positives? Is any reliability gain worth its latency and memory cost? These are empirical questions, not assumed advantages.
