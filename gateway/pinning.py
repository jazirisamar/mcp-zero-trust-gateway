import hashlib
import json
import os
from pathlib import Path


class ToolPinError(Exception):
    pass


def pins_path() -> Path:
    return Path(os.environ.get("PINS_PATH", Path(__file__).resolve().parent / "pins.json"))


def fingerprint(tools: list) -> str:
    data = [[t.name, t.description, t.inputSchema] for t in sorted(tools, key=lambda t: t.name)]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def check_pin(server: str, tools: list) -> None:
    try:
        expected = json.loads(pins_path().read_text(encoding="utf-8"))[server]
    except (OSError, ValueError, KeyError):
        raise ToolPinError(f"no approved tool definitions for server '{server}'") from None
    if fingerprint(tools) != expected:
        raise ToolPinError(f"tool definitions of server '{server}' changed (possible poisoning)")