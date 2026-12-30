import pytest

from gateway.normalize import normalize_path
from gateway.normalize import normalize_path, normalize_shell, normalize_sql

@pytest.fixture(autouse=True)
def root(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKSPACE_ROOT", str(tmp_path))


def test_normal_file():
    _, facts = normalize_path("src/app.py")
    assert facts == {"inside_workspace": True, "protected": False}


@pytest.mark.parametrize("path", ["../secret", "a/../../secret", "/etc/passwd"])
def test_escape(path):
    assert normalize_path(path)[1]["inside_workspace"] is False


@pytest.mark.parametrize("path", [".git/hooks/pre-commit", ".GIT/config", "demo.db"])
def test_protected(path):
    assert normalize_path(path)[1]["protected"] is True
@pytest.mark.parametrize("sql,single,category", [
    ("SELECT * FROM users", True, "read"),
    ("DELETE FROM users", True, "write"),
    ("DROP TABLE users", True, "other"),
    ("SELECT 1; DROP TABLE users", False, "other"),
])
def test_sql(sql, single, category):
    assert normalize_sql(sql) == {"single_statement": single, "category": category}


def test_shell_safe():
    assert normalize_shell("echo ok") == {"safe_chars": True, "argv": ["echo", "ok"]}


@pytest.mark.parametrize("command", [
    "echo a; rm -rf .", "echo $(whoami)", "echo a | sh", "echo a\nrm -rf .",
])
def test_shell_unsafe(command):
    assert normalize_shell(command)["safe_chars"] is False