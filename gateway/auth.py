"""Authentification : vérification stricte d'un JWT (HS256)."""
import os
import time
import uuid

import jwt

ALGORITHMS = ["HS256"]


class AuthError(Exception):
    pass


def _issuer() -> str:
    return os.environ.get("GATEWAY_JWT_ISSUER", "mcp-idp")


def _audience() -> str:
    return os.environ.get("GATEWAY_JWT_AUDIENCE", "mcp-gateway")


def _secret() -> str:
    secret = os.environ.get("GATEWAY_JWT_SECRET", "")
    if len(secret) < 32:
        raise AuthError("server misconfigured: GATEWAY_JWT_SECRET missing or < 32 chars")
    return secret


def verify_token(token: str) -> dict:
    """Renvoie l'identité {sub, role, scopes, jti} ou lève AuthError."""
    if not token:
        raise AuthError("missing token")
    try:
        claims = jwt.decode(
            token,
            _secret(),
            algorithms=ALGORITHMS,
            issuer=_issuer(),
            audience=_audience(),
            options={"require": ["exp", "iat", "iss", "aud", "sub"]},
        )
    except jwt.PyJWTError as e:
        raise AuthError(f"invalid token ({type(e).__name__})") from None

    scopes = claims.get("scopes", [])
    if not isinstance(scopes, list) or not all(isinstance(s, str) for s in scopes):
        raise AuthError("invalid token (bad scopes claim)")
    return {
        "sub": claims["sub"],
        "role": claims.get("role"),
        "scopes": scopes,
        "jti": claims.get("jti"),
    }


def issue_token(sub, role, scopes, ttl=3600, secret=None, issuer=None, audience=None) -> str:
    """Émet un token. Réservé aux scripts et tests (la gateway ne fait que vérifier)."""
    now = int(time.time())
    payload = {
        "sub": sub, "role": role, "scopes": scopes,
        "iat": now, "exp": now + ttl,
        "iss": issuer or _issuer(), "aud": audience or _audience(),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, secret or _secret(), algorithm="HS256")