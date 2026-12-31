from time import perf_counter
import json
from urllib.request import Request, urlopen


def generate(
    prompt: str,
    model: str,
    output_format=None,
    *,
    think: bool = False,
    show_output: bool = True
) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": True,
        "think": think
    }

    if  output_format is not None:
         payload["format"] = output_format

    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    parts = []
    start = perf_counter()
    first_token = None

    with urlopen(request, timeout=120) as response:
        for line in response:
            chunk = json.loads(line)
            token = chunk.get("response", "")

            if token and first_token is None:
                first_token = perf_counter() - start

            if show_output:
                print(token, end="", flush=True)
            parts.append(token)

    total = perf_counter() - start

    print("\n--- Performance ---")

    if first_token is not None:
        print(f"TTFT: {first_token:.3f} s")

    print(f"Total time: {total:.3f} s")

    return "".join(parts)
