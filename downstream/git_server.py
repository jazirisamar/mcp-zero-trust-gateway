"""Serveur MCP aval de démo : Git (volontairement naïf)."""
import os
import subprocess

from mcp.server.fastmcp import FastMCP

REPO = os.environ.get("WORKSPACE_ROOT", "workspace/project")

mcp = FastMCP("downstream-git")


def _git(*args: str) -> str:
    # stdin=DEVNULL : ne JAMAIS hériter du stdin du serveur MCP (c'est le canal JSON-RPC).
    # Sous Windows, un git qui lit ce tuyau bloque indéfiniment.
    r = subprocess.run(
        ["git", "-C", REPO, *args],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=20,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"},
    )
    return (r.stdout + r.stderr).strip()


@mcp.tool()
def status() -> str:
    """git status --short"""
    return _git("status", "--short")


@mcp.tool()
def log(max_count: int = 10) -> str:
    """git log --oneline"""
    return _git("log", "--oneline", f"-{max_count}")


@mcp.tool()
def commit(message: str) -> str:
    """git commit -am <message>"""
    return _git("commit", "-am", message)


@mcp.tool()
def push(remote: str = "origin", branch: str = "main", force: bool = False) -> str:
    """git push (destructif si force=True)"""
    args = ["push", remote, branch]
    if force:
        args.insert(1, "--force")
    return _git(*args)


@mcp.tool()
def reset_hard(ref: str = "HEAD") -> str:
    """git reset --hard (action destructive)"""
    return _git("reset", "--hard", ref)


if __name__ == "__main__":
    mcp.run()
