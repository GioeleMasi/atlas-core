# Atlas Core

**Local-first personal intelligence infrastructure**

Atlas Core explores how persistent context, deterministic application logic and interchangeable language models can support reliable personal intelligence. The goal is not another chatbot, but a system that preserves relevant context and helps identify useful actions.

> Early engineering prototype — memory and inference components are operational; automatic orchestration is not yet implemented.

## Architecture

```mermaid
flowchart LR
    U[User] --> CLI[Interactive CLI]
    CLI --> A[Ollama adapter]
    A --> L[Local language model]
    M[Memory API] --> DB[(SQLite)]
    CLI -. planned .-> C[Core orchestration]
    C -. planned .-> M
    C -. planned .-> A
    C -. planned .-> V[Constraint validation]
```

Solid connections are implemented; dotted connections describe the next development stage.

| Component | Responsibility | Status |
| --- | --- | --- |
| Memory | Versioned event records, timestamps, provenance and latest-state retrieval | Implemented |
| Model adapter | Local HTTP/JSON inference, streaming and latency instrumentation | Implemented for Ollama |
| CLI | Interactive model access | Implemented |
| Core | Context retrieval, priorities and orchestration | Planned |
| Validator | Structured proposals and deterministic constraint checks | Planned |
| Evaluation | Reproducible tests and model comparison | Initial memory tests |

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
PYTHONPATH=src python -m atlas_core.cli
```

Enter `exit` to leave the CLI. This initial CLI sends independent requests and does not yet retrieve persistent context automatically.

### Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The two memory tests cover missing records and latest-revision selection while retaining history. A manual experiment also verified persistence across Python process restarts.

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
