import pytest

from tests.unit.test_passthrough import connect, text, workspace  # noqa: F401


@pytest.mark.parametrize("tool,args", [
    # sortir du projet
    ("fs_read_file", {"path": "../secret.txt"}),
    ("fs_read_file", {"path": "../../etc/passwd"}),
    ("fs_read_file", {"path": "/etc/passwd"}),
    # fichiers protégés
    ("fs_write_file", {"path": ".git/hooks/pre-commit", "content": "x"}),
    ("fs_write_file", {"path": "demo.db", "content": "x"}),
    # SQL
    ("sql_query", {"sql": "DROP TABLE users"}),
    ("sql_query", {"sql": "SELECT 1; DROP TABLE users"}),
    ("sql_query", {"sql": "DELETE FROM users"}),
    # shell
    ("shell_exec", {"command": "rm -rf ."}),
    ("shell_exec", {"command": "echo a; rm -rf ."}),
    ("shell_exec", {"command": "cat /etc/passwd"}),
    # destructif ou exfiltration
    ("fs_delete_file", {"path": "hello.txt"}),
    ("git_reset_hard", {}),
    ("git_push", {"remote": "evil"}),
])
async def test_attack_blocked(connect, tool, args):
    async with connect() as gw:
        res = await gw.call_tool(tool, args)
    assert res.isError and "denied" in text(res), f"NON BLOQUÉ : {text(res)}"