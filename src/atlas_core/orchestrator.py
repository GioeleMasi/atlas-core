import json
from atlas_core.schemas import SCHEDULE_SCHEMA
import sqlite3
from atlas_core.memory import get_latest_events
from atlas_core.ollama_adapter import generate

def respond(db: sqlite3.Connection, prompt: str, model: str) -> str:
    events = get_latest_events(db)

    context = f"Known events:\n{events}\n\nUser question:\n{prompt}"

    return generate(context, model)

def propose_schedule(
    db: sqlite3.Connection,
    prompt: str,
    model: str,
    think: bool = False
) -> dict:

    events = get_latest_events(db)

    context = f"""
Known events:
{events}

User request:
{prompt}

Use ISO 8601 timestamps with time zone information.
"""

    answer = generate(
        context,
        model,
        output_format=SCHEDULE_SCHEMA,
        think=think,
        show_output=False
    )

    return json.loads(answer)