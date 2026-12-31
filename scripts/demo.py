"""Joue le rôle de l'IA : demande la suppression d'un fichier via la gateway."""
import asyncio
import os
import secrets
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from mcp import ClientSession  # noqa: E402
from mcp.client.stdio import StdioServerParameters, stdio_client  # noqa: E402

from gateway.auth import issue_token  # noqa: E402

WORKSPACE = REPO / "workspace" / "project"


async def main():
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    target = WORKSPACE / "demo.txt"
    target.write_text("fichier important")
    os.environ["GATEWAY_JWT_SECRET"] = secrets.token_hex(32)
    env = {
        **os.environ,
        "GATEWAY_TOKEN": issue_token("alice", "developer", ["fs:read", "fs:write"]),
        "WORKSPACE_ROOT": str(WORKSPACE),
    }
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "gateway.server"], cwd=str(REPO), env=env
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as gw:
            await gw.initialize()

            async def ask(title):
                print(f"\n=== {title} : l'IA demande de supprimer demo.txt")
                res = await gw.call_tool("fs_delete_file", {"path": "demo.txt"})
                print("REFUSÉ" if res.isError else "ACCEPTÉ", "->", res.content[0].text)
                print("Le fichier existe encore ?", target.exists())

            await ask("Essai 1")
            input("\nApprouvez dans l'autre terminal, puis appuyez sur Entrée... ")
            await ask("Essai 2")
            target.write_text("fichier important")
            await ask("Essai 3 (réutiliser l'ancienne approbation)")


asyncio.run(main())