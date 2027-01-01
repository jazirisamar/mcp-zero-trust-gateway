import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import ClientSession  # noqa: E402
from mcp.client.stdio import StdioServerParameters, stdio_client  # noqa: E402

from gateway.downstream import DOWNSTREAM_DIR, SERVERS  # noqa: E402
from gateway.pinning import fingerprint, pins_path  # noqa: E402


async def main():
    pins = {}
    for server, filename in SERVERS.items():
        params = StdioServerParameters(command=sys.executable,
                                       args=[str(DOWNSTREAM_DIR / filename)])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
        print(f"\n=== {server}")
        for tool in tools:
            print(f"- {tool.name} : {tool.description!r}")
        pins[server] = fingerprint(tools)
    if input("\nApprouver ces définitions ? (oui/non) ").strip().lower() == "oui":
        pins_path().write_text(json.dumps(pins, indent=2), encoding="utf-8")
        print("Empreintes enregistrées.")


asyncio.run(main())