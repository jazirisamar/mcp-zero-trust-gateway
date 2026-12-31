import hashlib
import json
import os
import time
import uuid
from pathlib import Path

import jwt


class ApprovalError(Exception):
    pass


def _dir() -> Path:
    default = Path(__file__).resolve().parent.parent / "approvals"
    return Path(os.environ.get("APPROVAL_DIR", default))


def _secret() -> str:
    secret = os.environ.get("GATEWAY_APPROVAL_SECRET", "")
    if len(secret) < 32:
        raise ApprovalError("GATEWAY_APPROVAL_SECRET missing or < 32 chars")
    return secret


def request_id(sub: str, tool: str, args: dict) -> str:
    data = json.dumps({"sub": sub, "tool": tool, "args": args}, sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def read_pending(rid: str) -> dict:
    request = json.loads((_dir() / f"{rid}.json").read_text())
    if request_id(**request) != rid:
        raise ApprovalError("pending request was modified")
    return request


def approve(rid: str, ttl: int = 300) -> None:
    now = int(time.time())
    claims = {"req": rid, "iat": now, "exp": now + ttl, "jti": uuid.uuid4().hex}
    token = jwt.encode(claims, _secret(), algorithm="HS256")
    (_dir() / f"{rid}.token").write_text(token)


def check_approval(sub: str, tool: str, args: dict) -> None:
    rid = request_id(sub, tool, args)
    token_file = _dir() / f"{rid}.token"
    secret = _secret()
    if not token_file.exists():
        _dir().mkdir(parents=True, exist_ok=True)
        request = {"sub": sub, "tool": tool, "args": args}
        (_dir() / f"{rid}.json").write_text(json.dumps(request))
        raise ApprovalError(f"human approval required, request_id={rid}")
    try:
        claims = jwt.decode(token_file.read_text(), secret, algorithms=["HS256"],
                            options={"require": ["exp", "jti", "req"]})
    except jwt.PyJWTError as e:
        token_file.unlink(missing_ok=True)
        raise ApprovalError(f"invalid approval ({type(e).__name__})") from None
    if claims["req"] != rid:
        raise ApprovalError("approval is for another request")
    used = _dir() / "used"
    used.mkdir(exist_ok=True)
    try:
        (used / claims["jti"]).open("x").close()
    except FileExistsError:
        raise ApprovalError("approval already used") from None
    token_file.unlink(missing_ok=True)