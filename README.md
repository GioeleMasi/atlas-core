# Atlas Core

**Local-first personal intelligence infrastructure**

Atlas Core explores how persistent context, deterministic application logic and interchangeable language models can support reliable personal intelligence. The goal is not another chatbot, but a system that preserves relevant context and helps identify useful actions.

> Early engineering prototype — memory-backed CLI, structured proposal generation interface and deterministic validator components. Automatic validation of model proposals is not yet integrated.

## Architecture

```mermaid
flowchart TD
    U[User] --> CLI[Interactive CLI]
    CLI --> C[Orchestrator: respond]
    C --> M[Memory API]
    M --> DB[(SQLite)]
    C --> A[Ollama adapter]
    A --> L[Local language model]
    S[Orchestrator: propose_schedule] --> M
    S --> A
    J[Schedule schema] --> S
    S -. integration pending .-> V[Deterministic validator]
    S -. optional, planned .-> Q[Independent model reviewer]
    Q -. planned .-> V
    V -. planned .-> D[Core acceptance or feedback]
```

Solid connections are implemented in code; dotted connections are planned. The structured scheduling path and validator exist separately and have not yet been validated end to end.

| Component | Responsibility | Status |
| --- | --- | --- |
| Memory | Versioned event records, timestamps, provenance and latest-state retrieval | Implemented |
| Model adapter | Local HTTP/JSON inference, streaming and latency instrumentation | Implemented for Ollama |
| CLI | Interactive memory-backed model access | Implemented |
| Core | Latest-event context retrieval and structured generation interface | Partial: retrieval of all current events; selective retrieval, priorities and routing pending |
| Validator | Time zones, positive durations, overlaps, unique IDs and minimum durations | Implemented and manually checked; automatic invocation pending |
| Evaluation | Reproducible tests and model comparison | Two automated memory tests; manual validator checks; comparative inference evaluation pending |

### Design principles

- Keep application state and factual records outside the language model.
- Retain event history rather than silently overwrite prior information.
- Treat model output as a proposal, not as authoritative state.
- Use deterministic checks for measurable constraints; reserve model judgment for interpretation and planning.
- Keep the system local-first and avoid coupling the core to a single model.

## Repository structure

```text
src/atlas_core/
├── __init__.py
├── memory.py
├── ollama_adapter.py
├── orchestrator.py
├── schemas.py
├── validator.py
└── cli.py
tests/
└── test_memory.py
```

## Run locally

Requires Python 3.13 (tested), Ollama, and the Qwen model used by the current CLI. The Python prototype uses only the standard library.

In a local Ollama terminal:

```bash
OLLAMA_NO_CLOUD=1 ollama serve
```

In a second terminal, from the repository root:

```bash
ollama pull qwen3.5:9b-q4_K_M
python3.13 -m venv .venv
source .venv/bin/activate
mkdir -p .scratch
PYTHONPATH=src python -c 'import sqlite3; from atlas_core.memory import initialize_schema; db=sqlite3.connect(".scratch/atlas.db"); initialize_schema(db); db.commit(); db.close()'
PYTHONPATH=src python -m atlas_core.cli
```

Enter `exit` to leave the CLI. The initialization command creates an empty, ignored local database. The CLI retrieves the latest recorded revision of each event and sends these records alongside the current question. It does not yet maintain conversation history, select relevant events semantically or automatically route scheduling requests to the validator.

### Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The two memory tests cover missing records and latest-revision selection while retaining history. A manual experiment also verified persistence across Python process restarts. See the engineering log for the separate validator checks. The validator assumes correctly shaped input; full schema validation and fixed deadlines are not implemented yet.

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md) for milestones, measured observations, engineering decisions and known limitations. Test scenarios use synthetic data. Local databases, credentials and virtual environments are excluded from version control.

## Data and security policy

This is a public engineering repository. Only source code, documentation and synthetic test data belong in version control.

- Never commit API keys, access tokens, passwords, private keys, real user records, personal identifiers or confidential company data.
- Keep secrets in local environment variables or an ignored local configuration file; use placeholders in documentation.
- Keep persistent databases, SQLite sidecar files, scratch experiments and model/runtime data outside tracked files.
- Review staged changes before every commit (`git diff --staged` and `git status`). Ignore rules are a preventive measure, not a substitute for inspection or secret scanning.
- If a credential is ever exposed, revoke or rotate it immediately. Deleting a file in a later commit does not erase its Git history.

Automated secret scanning and CI safeguards can be evaluated as the project grows; they are not currently implemented by Atlas Core.
