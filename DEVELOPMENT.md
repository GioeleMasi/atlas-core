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

**2026-12-30 to 2026-12-31 · Partially implemented; see milestones 004 and 005**

- Connect the memory API to the application flow automatically (implemented for the CLI).
- Define structured model proposals and validate their format.
- Enforce timing and priority constraints independently of the model.
- Explore independent model-based review for qualitative errors; agreement between models is not proof of correctness.
- Compare Qwen and Gemma sequentially with identical test inputs and documented configuration, recording latency and failures.

### Current boundaries

The CLI now retrieves all latest event revisions automatically; it does not maintain conversation history or perform selective retrieval. Ollama is the only implemented provider adapter; a provider-neutral interface is still planned. A prototype validator exists separately from the inference path. No autonomous actions, production-ready validator or cross-model benchmark are implemented.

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

**Status: original design proposal; individual components are now implemented, but automatic validation and review are not.**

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

## 004 — Memory-backed orchestration and structured output

**2026-12-30 · Implemented and manually exercised**

- Added `get_latest_events()`: retrieve the latest revision per event key. The initial implementation queries all distinct keys and then performs a lookup per key; it is not semantic retrieval.
- Connected `respond()` to the memory API and changed the CLI to use that path.
- Added optional output format support to the Ollama adapter; streamed response chunks are still accumulated and returned as text.
- Parsed a JSON-mode model response with Python's standard-library `json.loads()`.

### Observed behavior

| Synthetic request | Observation | TTFT proxy | Total |
| --- | --- | ---: | ---: |
| Appointments on 2026-12-30 (orchestrator) | Correct latest revision: interview at 11:00 UTC | 5.879 s | 10.345 s |
| Unknown interview location | Acknowledged missing location; suggested checking invitation | 0.632 s | 8.268 s |
| Appointment lookup (CLI) | Correct latest revision at 11:00 UTC | 0.907 s | 4.117 s |
| Three facts about Earth, JSON mode | Parseable JSON; at least one false factual claim | 4.849 s | 16.241 s |

The JSON response incorrectly claimed Earth was the only celestial body with a significant protective magnetic field. Structural validity is not factual validity. These timings are individual observed requests, not controlled throughput or accuracy benchmarks.

**Limitations:** raw tuple context is ambiguous (the source field was described as a label), all current records are supplied regardless of relevance, and the CLI uses an ignored scratch database. No conversation history or automatic memory writes are implemented.

## 005 — Structured scheduling and dynamic constraints

**2026-12-31 · Components implemented; integration pending**

### Design decisions

- Use a scheduling-specific JSON Schema with a list of proposals, stable activity identifiers, timestamps, short proposal rationale, assumptions, missing information and observations.
- Do not require the generator to select a verdict such as `no_feasible_plan`. A failed attempt to find a plan is not evidence that no feasible plan exists. Schema design may itself affect model behavior; compare free-text and structured generation experimentally.
- Keep ordinary conversation (`respond()`) separate from the scheduling interface (`propose_schedule()`). Structured output is parsed internally and can be buffered instead of displayed immediately; performance statistics remain visible.
- Expose reasoning-mode configuration as `think` and streamed text visibility as `show_output`. No new generation-length cap was introduced.

### Deterministic validator

`validate_schedule(proposal, minimum_minutes)` checks timezone-aware timestamps, positive durations, overlaps, unique activity IDs, missing required activities and minimum durations supplied independently of the proposal.

The validator does not optimize the schedule or decide qualitative priorities. For the current prototype, each activity ID represents a single contiguous block. A duration minimum is not equivalent to an exact duration or a deadline.

### Observed micro-tests (in memory)

| Case | Expected | Observed |
| --- | --- | --- |
| Gym and breakfast overlap | Report overlap | Pass |
| Adjacent intervals | No violations | Pass |
| 40-minute commute, minimum 60 | Report insufficient duration | Pass |
| 60-minute commute, minimum 60 | No violations | Pass |
| Required commute absent | Report missing activity | Pass |
| Repeated activity ID | Report duplicate | Pass |
| Invalid timestamp | Report invalid timestamp | Pass |

A first implementation falsely reported every constrained activity as a duplicate because its identifier was checked against the same set twice. Removing the second check corrected the regression. The five duration/identity/timestamp cases were then rerun successfully. These were manual micro-tests, not an automated validator suite. The two existing automated memory tests also passed when rerun.

### Next milestone

1. Validate complete output shape and enforce fixed deadlines, required ordering and consistency with verified event data. Handle malformed responses and missing fields explicitly.
2. Connect a single core-owned constraint set to generation and validation; validate proposals before presenting them. Currently, `propose_schedule()` does not call the validator or pass a separate authoritative constraints object.
3. Run the original synthetic morning-planning scenario with the same prompt and documented settings, comparing free-text versus structured output and thinking enabled versus disabled. Keep cold/warm runs separate and collect actual token throughput.
4. Evaluate an independent second model reviewer sequentially. Review qualitative issues against original evidence, optionally preceded by cheap deterministic checks; perform final core validation before accepting a proposal. Measure incremental reliability, false positives and latency instead of assuming two models are better than one.
5. Add reproducible validator and integration tests, bounded retries and explicit uncertainty handling.

No end-to-end scheduling inference or cross-model evaluation has been completed for this new pipeline. The current model adapter is still Ollama-specific and no cloud or external actions are needed for these prototype components.
