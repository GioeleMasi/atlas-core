from atlas_core.ollama_adapter import generate

model = "qwen3.5:9b-q4_K_M"

print("ATLAS CORE ONLINE")

while True:
    prompt = input("\nYou > ")

    if prompt.lower() == "exit":
        break

    if not prompt.strip():
        continue

    print("\nAtlas > ", end="", flush=True)
    generate(prompt, model)
