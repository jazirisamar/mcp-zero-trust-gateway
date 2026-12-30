"""Usage : python scripts/make_token.py valid|expired|wrong_aud|wrong_iss|tampered|alg_none|no_exp
(nécessite GATEWAY_JWT_SECRET d'au moins 32 caractères dans l'environnement)"""
import base64
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import jwt  # noqa: E402

from gateway.auth import issue_token  # noqa: E402

SCOPES = ["fs:read", "fs:write", "sql:read", "git:read"]


def b64(d: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b"=").decode()


def make(kind: str) -> str:
    if kind == "valid":
        return issue_token("alice", "developer", SCOPES)
    if kind == "expired":
        return issue_token("alice", "developer", SCOPES, ttl=-60)
    if kind == "wrong_aud":
        return issue_token("alice", "developer", SCOPES, audience="autre-service")
    if kind == "wrong_iss":
        return issue_token("alice", "developer", SCOPES, issuer="attaquant")
    if kind == "tampered":
        h, p, sig = issue_token("alice", "developer", SCOPES).split(".")
        claims = json.loads(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)))
        claims["scopes"] = ["*"]  # élévation de privilèges, signature inchangée
        return f"{h}.{b64(claims)}.{sig}"
    if kind == "alg_none":
        now = int(time.time())
        claims = {"sub": "alice", "scopes": ["*"], "iat": now, "exp": now + 3600,
                  "iss": "mcp-idp", "aud": "mcp-gateway"}
        return f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64(claims)}."
    if kind == "no_exp":
        return jwt.encode({"sub": "alice", "iss": "mcp-idp", "aud": "mcp-gateway",
                           "iat": int(time.time())},
                          os.environ["GATEWAY_JWT_SECRET"], algorithm="HS256")
    raise SystemExit(f"unknown kind: {kind}")


if __name__ == "__main__":
    print(make(sys.argv[1] if len(sys.argv) > 1 else "valid"))