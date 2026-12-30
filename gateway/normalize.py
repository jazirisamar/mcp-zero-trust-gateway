import os
from pathlib import Path
import re
import sqlparse

def workspace_root() -> Path:
    return Path(os.environ.get("WORKSPACE_ROOT", "workspace/project")).resolve()


def _is_protected(parts: tuple[str, ...]) -> bool:
    for part in parts:
        low = part.lower()
        # Alias Windows : "git~1", ".git.", "fichier::$DATA"
        if "~" in low or ":" in low or low != low.rstrip(". "):
            return True
        # .git : hooks exécutables. *.db : contournement des règles SQL.
        if low == ".git" or low.endswith((".db", ".db-journal", ".db-wal", ".db-shm")):
            return True
    return False


def normalize_path(raw: str) -> tuple[str, dict]:
    root = workspace_root()
    real = Path(os.path.realpath(os.path.join(root, raw)))
    inside = real == root or root in real.parents
    protected = inside and _is_protected(real.relative_to(root).parts)
    return str(real), {"inside_workspace": inside, "protected": protected}
# Aucun métacaractère de sh ni de cmd.exe
_SHELL_SAFE = re.compile(r"[A-Za-z0-9 _.,-]+")


def normalize_sql(sql: str) -> dict:
    statements = [s for s in sqlparse.split(sql) if s.strip()]
    single = len(statements) == 1 and ";" not in sql.strip().removesuffix(";")
    category = "other"
    if single:
        kind = sqlparse.parse(statements[0])[0].get_type()
        if kind == "SELECT":
            category = "read"
        elif kind in ("INSERT", "UPDATE", "DELETE"):
            category = "write"
    return {"single_statement": single, "category": category}


def normalize_shell(command: str) -> dict:
    ok = _SHELL_SAFE.fullmatch(command) is not None
    return {"safe_chars": ok, "argv": command.split() if ok else []}


def normalize(tool: str, args: dict) -> tuple[dict, dict]:
    safe, facts = dict(args), {}
    if tool.startswith("fs_"):
        safe["path"], facts = normalize_path(args["path"])
    elif tool == "sql_query":
        facts = normalize_sql(args["sql"])
    elif tool == "shell_exec":
        facts = normalize_shell(args["command"])
        if facts["argv"]:
            safe["command"] = " ".join(facts["argv"])
    return safe, facts