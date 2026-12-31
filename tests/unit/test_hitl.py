import re

import pytest

from gateway.hitl import ApprovalError, approve, check_approval, request_id
from tests.unit.test_passthrough import connect, text, workspace  # noqa: F401

ARGS = {"path": "a.txt"}


@pytest.fixture(autouse=True)
def approval_env(tmp_path, monkeypatch):
    monkeypatch.setenv("APPROVAL_DIR", str(tmp_path / "approvals"))
    monkeypatch.setenv("GATEWAY_APPROVAL_SECRET", "approval-secret-for-tests-32-chars!!")


def ask(args=ARGS) -> str:
    with pytest.raises(ApprovalError):
        check_approval("alice", "fs_delete_file", args)
    return request_id("alice", "fs_delete_file", args)


def test_single_use_and_replay(tmp_path):
    rid = ask()
    approve(rid)
    token_file = tmp_path / "approvals" / f"{rid}.token"
    copy = token_file.read_text()
    check_approval("alice", "fs_delete_file", ARGS)
    token_file.write_text(copy)
    with pytest.raises(ApprovalError, match="already used"):
        check_approval("alice", "fs_delete_file", ARGS)


def test_bound_to_exact_call():
    approve(ask())
    ask({"path": "other.txt"})


def test_expired():
    approve(ask(), ttl=-1)
    with pytest.raises(ApprovalError, match="invalid approval"):
        check_approval("alice", "fs_delete_file", ARGS)


async def test_delete_after_human_approval(connect, workspace):
    async with connect() as gw:
        first = await gw.call_tool("fs_delete_file", {"path": "hello.txt"})
        assert first.isError and (workspace / "hello.txt").exists()
        approve(re.search(r"request_id=([0-9a-f]{64})", text(first)).group(1))
        second = await gw.call_tool("fs_delete_file", {"path": "hello.txt"})
    assert not second.isError, text(second)
    assert not (workspace / "hello.txt").exists()