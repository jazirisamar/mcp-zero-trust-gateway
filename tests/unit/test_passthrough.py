"""Test de bout en bout : client MCP -> gateway -> serveurs aval, avec un token VALIDE,
puis deux refus (token invalide, arguments invalides)."""
import contextlib
import os
import subprocess
import sys
from pathlib import Path

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from gateway.auth import issue_token
from tests.conftest import TEST_SECRET

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def workspace(tmp_path):
    ws = tmp_path / "project"
    ws.mkdir()
    (ws / "hello.txt").write_text("bonjour")
    subprocess.run(["git", "init", "-q", str(ws)], check=True)
    return ws


@pytest.fixture
def connect(workspace, tmp_path):
    """Gestionnaire de contexte ouvrant une session client vers la gateway."""

    @contextlib.asynccontextmanager
    async def _open(token=None):
        if token is None:
            token = issue_token("alice", "developer",["fs:read", "fs:write", "sql:read", "git:read", "shell:exec"], secret=TEST_SECRET)
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "gateway.server"],
            cwd=str(REPO),
            env={
                **os.environ,
                "WORKSPACE_ROOT": str(workspace),
                "AUDIT_PATH": str(tmp_path / "audit.jsonl"),
                "GATEWAY_TRANSPORT": "stdio",
                "GATEWAY_JWT_SECRET": TEST_SECRET,
                "GATEWAY_TOKEN": token,
            },
        )
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as session:
                await session.initialize()
                yield session

    return _open


def text(result) -> str:
    return "\n".join(b.text for b in result.content if b.type == "text")


async def test_lists_expected_tools(connect):
    async with connect() as gw:
        tools = {t.name for t in (await gw.list_tools()).tools}
    assert {"fs_read_file", "fs_write_file", "git_status", "sql_query", "shell_exec"} <= tools


async def test_fs_read_through_gateway(connect, workspace):
    async with connect() as gw:
        res = await gw.call_tool("fs_read_file", {"path": str(workspace / "hello.txt")})
    assert "bonjour" in text(res)


async def test_fs_write_then_list(connect, workspace):
    async with connect() as gw:
        await gw.call_tool("fs_write_file", {"path": str(workspace / "a.txt"), "content": "x"})
        res = await gw.call_tool("fs_list_dir", {"path": str(workspace)})
    assert "a.txt" in text(res)


async def test_sql_through_gateway(connect):
    async with connect() as gw:
        res = await gw.call_tool("sql_query", {"sql": "SELECT name FROM users ORDER BY id"})
    assert "alice" in text(res)


async def test_shell_through_gateway(connect):
    async with connect() as gw:
        res = await gw.call_tool("shell_exec", {"command": "echo ok"})
    assert "ok" in text(res)


async def test_git_status_through_gateway(connect, workspace):
    (workspace / "new.txt").write_text("n")
    async with connect() as gw:
        res = await gw.call_tool("git_status", {})
    assert "new.txt" in text(res)


async def test_audit_written(connect, workspace, tmp_path):
    async with connect() as gw:
        await gw.call_tool("fs_read_file", {"path": str(workspace / "hello.txt")})
    lines = (tmp_path / "audit.jsonl").read_text().strip().splitlines()
    assert len(lines) == 1 and '"fs_read_file"' in lines[0]


async def test_invalid_token_denied_and_audited(connect, workspace, tmp_path):
    target = workspace / "pwned.txt"
    async with connect(token="not-a-jwt") as gw:
        res = await gw.call_tool("fs_write_file", {"path": str(target), "content": "x"})
    assert res.isError
    assert not target.exists(), "l'appel aval a eu lieu malgré le refus !"
    assert '"deny"' in (tmp_path / "audit.jsonl").read_text()


async def test_schema_violation_denied(connect):
    async with connect() as gw:
        res = await gw.call_tool("git_push", {"branch": "--force"})
    assert res.isError