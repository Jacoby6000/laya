"""Check that the HTTP server actually serves the English checkpoint on Intel XPU."""
import json
import os
from pathlib import Path
import sys
from urllib.request import Request, urlopen


def check_device(health):
    device = health.get("checkpoint_devices", {}).get("english", "")
    fallbacks = health.get("cpu_fallbacks", {}).get("english", {}).get("count")
    if device.split(":", 1)[0] != "xpu" or fallbacks != 0:
        raise RuntimeError(f"Expected English on XPU with no CPU fallback; got {device!r}, count={fallbacks!r}")
    return device


def main():
    base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("LAYA_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    fixture = Path(__file__).resolve().parents[1] / "examples/docker/request.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    payload["model"] = "english"
    with urlopen(Request(base + "/v1/systemone", json.dumps(payload).encode(), headers), timeout=180) as response:
        result = json.load(response)
    if set(result.get("answers", {})) != set(payload["questions"]):
        raise RuntimeError("SystemOne did not answer every question")
    with urlopen(Request(base + "/health", headers=headers), timeout=10) as response:
        print(f"SystemOne inference passed on {check_device(json.load(response))}")


if __name__ == "__main__":
    main()
