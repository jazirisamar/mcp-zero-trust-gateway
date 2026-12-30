import pytest

from gateway.auth import AuthError, verify_token
from scripts.make_token import make


def test_valid_token_gives_identity():
    ident = verify_token(make("valid"))
    assert ident["sub"] == "alice" and "fs:read" in ident["scopes"]


@pytest.mark.parametrize(
    "kind", ["expired", "wrong_aud", "wrong_iss", "tampered", "alg_none", "no_exp"]
)
def test_bad_tokens_rejected(kind):
    with pytest.raises(AuthError):
        verify_token(make(kind))


@pytest.mark.parametrize("bad", ["", "abc", "a.b.c"])
def test_garbage_rejected(bad):
    with pytest.raises(AuthError):
        verify_token(bad)


def test_fail_closed_when_secret_missing(monkeypatch):
    token = make("valid")
    monkeypatch.setenv("GATEWAY_JWT_SECRET", "short")
    with pytest.raises(AuthError):
        verify_token(token)