import pytest

from gateway.audit import verify, write_entry


@pytest.fixture
def log(tmp_path):
    path = tmp_path / "audit.jsonl"
    for tool in ("fs_read_file", "sql_query", "shell_exec"):
        write_entry(path, "alice", tool, {}, "deny", "test")
    return path


def test_intact(log):
    assert verify(log)[0]


@pytest.mark.parametrize("tamper", [
    lambda lines: [lines[0].replace("alice", "bob"), *lines[1:]],  # modification
    lambda lines: [lines[0], lines[2]],                            # suppression
    lambda lines: [lines[1], lines[0], lines[2]],                  # réordonnancement
])
def test_tampering_detected(log, tamper):
    log.write_text("\n".join(tamper(log.read_text().splitlines())) + "\n")
    assert not verify(log)[0]


def test_file_content_not_logged(tmp_path):
    path = tmp_path / "a.jsonl"
    write_entry(path, "alice", "fs_write_file", {"content": "MOT-DE-PASSE"}, "allow", "test")
    assert "MOT-DE-PASSE" not in path.read_text() and verify(path)[0]