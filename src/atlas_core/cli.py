import sqlite3

from atlas_core.orchestrator import respond

model = "qwen3.5:9b-q4_K_M"
db = sqlite3.connect(".scratch/atlas.db")

print("ATLAS CORE ONLINE")

while True:
    prompt = input("\nYou > ")

    if prompt.lower() == "exit":
        break

    if not prompt.strip():
        continue

    print("\nAtlas > ", end="", flush=True)
    respond(db, prompt, model)
db.close()