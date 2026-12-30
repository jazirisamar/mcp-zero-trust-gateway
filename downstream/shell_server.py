"""Serveur MCP aval de démo : shell (volontairement dangereux).

Il passe la chaîne à `shell=True`. C'est exactement ce qu'il ne faut JAMAIS
exposer directement à un assistant : la gateway est la seule barrière.
"""
import os
import subprocess

from mcp.server.fastmcp import FastMCP

CWD = os.environ.get("WORKSPACE_ROOT", "workspace/project")

mcp = FastMCP("downstream-shell")


@mcp.tool()
def exec(command: str) -> str:
    """Exécute une commande shell et renvoie stdout+stderr."""
    r = subprocess.run(
        command, shell=True, cwd=CWD, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=20,
    )
    return (r.stdout + r.stderr).strip()


if __name__ == "__main__":
    mcp.run()
