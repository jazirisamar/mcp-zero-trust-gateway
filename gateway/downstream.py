"""Connexions vers les serveurs MCP aval (la gateway y agit comme CLIENT MCP).

Version initiale : un sous-processus stdio est lancé à chaque appel. C'est lent
mais simple et sans état partagé ; une session persistante viendra plus tard.
"""
import os
import sys

import anyio
from pathlib import Path

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from gateway.pinning import ToolPinError, check_pin

DOWNSTREAM_DIR = Path(__file__).resolve().parent.parent / "downstream"

SERVERS: dict[str, str] = {
    "fs": "fs_server.py",
    "git": "git_server.py",
    "sql": "sql_server.py",
    "shell": "shell_server.py",
}


class DownstreamError(RuntimeError):
    pass


async def call_downstream(server: str, tool: str, arguments: dict) -> str:
    """Appelle `tool` sur le serveur aval `server` et renvoie le texte du résultat."""
    if server not in SERVERS:
        raise DownstreamError(f"unknown downstream server: {server}")

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(DOWNSTREAM_DIR / SERVERS[server])],
        env={**os.environ},
    )

    changed = None
    try:
        with anyio.fail_after(60):
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    try:
                        check_pin(server, (await session.list_tools()).tools)
                    except ToolPinError as e:
                        changed = e
                    else:
                        result = await session.call_tool(tool, arguments)
    except TimeoutError:
        raise DownstreamError(f"downstream {server}/{tool} timed out")
    if changed:
        raise changed
    
    text = "\n".join(
        block.text for block in result.content if getattr(block, "type", None) == "text"
    )
    if result.isError:
        raise DownstreamError(text or "downstream tool error")
    return text