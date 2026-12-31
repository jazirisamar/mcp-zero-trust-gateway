"""MCP Security Gateway : étape 1, passe-plat avec pipeline en points d'ancrage.

ATTENTION : à ce stade AUCUNE sécurité n'est appliquée. Chaque étape du pipeline
est un point d'ancrage (stub) qui laisse tout passer. Elles seront remplacées une
à une : JWT -> JSON Schema -> normalisation -> OPA -> HITL -> audit chaîné.
"""
import json
import os
import sys
import time
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from gateway.auth import AuthError, verify_token
from gateway.downstream import DownstreamError, call_downstream
from gateway.schemas import SchemaError, validate_args
from gateway.normalize import normalize
from gateway.opa_client import OPAError, decide
from gateway.hitl import ApprovalError, check_approval

AUDIT_PATH = Path(os.environ.get("AUDIT_PATH", "audit/audit.jsonl"))

mcp = FastMCP(
    "zero-trust-gateway",
    host=os.environ.get("GATEWAY_HOST", "127.0.0.1"),
    port=int(os.environ.get("GATEWAY_PORT", "8000")),
)


# --- Points d'ancrage du pipeline (stubs) ------------------------------------

def authenticate() -> dict:
    """JWT vérifié à CHAQUE appel. En stdio, le token vient de GATEWAY_TOKEN."""
    return verify_token(os.environ.get("GATEWAY_TOKEN", ""))




def audit(identity: dict, tool: str, args: dict, decision: str, rule: str) -> None:
    """TODO étape 5 : chaîne de hash. Pour l'instant : JSONL simple, NON infalsifiable."""
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": time.time(),
        "identity": identity.get("sub"),
        "tool": tool,
        "args": args,
        "decision": decision,
        "rule": rule,
    }
    with AUDIT_PATH.open("a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")


# --- Pipeline commun ---------------------------------------------------------

async def guarded(tool: str, server: str, downstream_tool: str, args: dict) -> str:
    try:
        identity = authenticate()
    except AuthError as e:
        audit({"sub": "unauthenticated"}, tool, args, "deny", f"auth: {e}")
        raise PermissionError(f"denied: {e}") from None

    def deny(rule: str) -> PermissionError:
        audit(identity, tool, args, "deny", rule)
        return PermissionError(f"denied: {rule}")

    try:
        validate_args(tool, args)
    except SchemaError as e:
        raise deny(f"schema: {e}") from None

    try:
        safe_args, facts = normalize(tool, args)
    except (OSError, ValueError, RuntimeError) as e:
        raise deny(f"normalize: {type(e).__name__}") from None

    try:
        decision = await decide(
            {"identity": identity, "tool": tool, "args": safe_args, "facts": facts}
        )
    except OPAError as e:
        raise deny(str(e)) from None

    if not decision["allow"]:
        raise deny(decision["reason"])
    if decision["requires_approval"]:
            try:
              check_approval(identity["sub"], tool, safe_args)
            except ApprovalError as e:
                raise deny(str(e)) from None

    audit(identity, tool, args, "allow", decision["reason"])
    try:
        return await call_downstream(server, downstream_tool, safe_args)
    except DownstreamError as e:
        return f"downstream error: {e}"
# --- Outils exposés à l'assistant -------------------------------------------

@mcp.tool()
async def fs_read_file(path: str) -> str:
    """Lit un fichier."""
    return await guarded("fs_read_file", "fs", "read_file", {"path": path})


@mcp.tool()
async def fs_write_file(path: str, content: str) -> str:
    """Écrit un fichier."""
    return await guarded("fs_write_file", "fs", "write_file", {"path": path, "content": content})


@mcp.tool()
async def fs_list_dir(path: str) -> str:
    """Liste un dossier."""
    return await guarded("fs_list_dir", "fs", "list_dir", {"path": path})


@mcp.tool()
async def fs_delete_file(path: str) -> str:
    """Supprime un fichier (destructif)."""
    return await guarded("fs_delete_file", "fs", "delete_file", {"path": path})


@mcp.tool()
async def git_status() -> str:
    """git status."""
    return await guarded("git_status", "git", "status", {})


@mcp.tool()
async def git_log(max_count: int = 10) -> str:
    """git log."""
    return await guarded("git_log", "git", "log", {"max_count": max_count})


@mcp.tool()
async def git_commit(message: str) -> str:
    """git commit."""
    return await guarded("git_commit", "git", "commit", {"message": message})


@mcp.tool()
async def git_push(remote: str = "origin", branch: str = "main", force: bool = False) -> str:
    """git push (destructif si force)."""
    return await guarded(
        "git_push", "git", "push", {"remote": remote, "branch": branch, "force": force}
    )


@mcp.tool()
async def git_reset_hard(ref: str = "HEAD") -> str:
    """git reset --hard (destructif)."""
    return await guarded("git_reset_hard", "git", "reset_hard", {"ref": ref})


@mcp.tool()
async def sql_query(sql: str) -> str:
    """Exécute une requête SQL."""
    return await guarded("sql_query", "sql", "query", {"sql": sql})


@mcp.tool()
async def shell_exec(command: str) -> str:
    """Exécute une commande shell."""
    return await guarded("shell_exec", "shell", "exec", {"command": command})


def main() -> None:
    transport = os.environ.get("GATEWAY_TRANSPORT", "stdio")
    print(f"gateway starting (transport={transport})", file=sys.stderr)
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
