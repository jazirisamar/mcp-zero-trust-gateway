import os

import httpx


class OPAError(Exception):
    pass


async def decide(document: dict) -> dict:
    url = os.environ.get("OPA_URL", "http://127.0.0.1:8181").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            r = await client.post(f"{url}/v1/data/mcp/authz/decision", json={"input": document})
            r.raise_for_status()
            result = r.json()["result"]
        if not (isinstance(result["allow"], bool)
                and isinstance(result["requires_approval"], bool)
                and isinstance(result["reason"], str)):
            raise ValueError("bad decision")
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as e:
        raise OPAError(f"policy engine unavailable ({type(e).__name__})") from None
    return result