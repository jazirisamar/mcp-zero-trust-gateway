import hashlib
import json
import time
from pathlib import Path

GENESIS = "0" * 64


def _digest(entry: dict) -> str:
    data = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def _last_hash(path: Path) -> str:
    if not path.exists():
        return GENESIS
    lines = path.read_text(encoding="utf-8").splitlines()
    return json.loads(lines[-1])["hash"] if lines else GENESIS


def write_entry(path: Path, identity: str, tool: str, args: dict, decision: str, rule: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if "content" in args:  # ne pas copier le contenu des fichiers
        digest = hashlib.sha256(str(args["content"]).encode()).hexdigest()
        args = {**args, "content": f"sha256:{digest}"}
    entry = {"ts": time.time(), "identity": identity, "tool": tool, "args": args,
             "decision": decision, "rule": rule, "prev_hash": _last_hash(path)}
    entry["hash"] = _digest(entry)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")


def verify(path: Path) -> tuple[bool, str]:
    previous = GENESIS
    lines = path.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, start=1):
        try:
            entry = json.loads(line)
            stored = entry.pop("hash")
            ok = entry["prev_hash"] == previous and _digest(entry) == stored
        except (ValueError, KeyError, TypeError, AttributeError):
            ok = False
        if not ok:
            return False, f"CHAINE CASSEE à la ligne {number}"
        previous = stored
    return True, f"chaine intacte : {len(lines)} lignes, dernière empreinte {previous}"