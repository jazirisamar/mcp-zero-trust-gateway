"""Serveur MCP aval de démo : système de fichiers.

VOLONTAIREMENT NAÏF : il fait confiance à ses arguments. C'est la gateway
qui doit appliquer allowlist de chemins et séparation lecture/écriture.
"""
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

ROOT = Path(os.environ.get("WORKSPACE_ROOT", "workspace/project")).resolve()

mcp = FastMCP("downstream-fs")


@mcp.tool()
def read_file(path: str) -> str:
    """Lit un fichier texte."""
    return Path(path).read_text()


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Écrit (ou écrase) un fichier texte."""
    Path(path).write_text(content)
    return f"wrote {len(content)} bytes to {path}"


@mcp.tool()
def list_dir(path: str) -> list[str]:
    """Liste le contenu d'un dossier."""
    return sorted(p.name for p in Path(path).iterdir())


@mcp.tool()
def delete_file(path: str) -> str:
    """Supprime un fichier (action destructive)."""
    Path(path).unlink()
    return f"deleted {path}"


if __name__ == "__main__":
    mcp.run()
