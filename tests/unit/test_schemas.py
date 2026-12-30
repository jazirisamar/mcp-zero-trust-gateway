import pytest

from gateway.schemas import SCHEMAS, SchemaError, validate_args


def test_valid_calls_pass():
    validate_args("fs_read_file", {"path": "/workspace/project/a.txt"})
    validate_args("git_push", {"remote": "origin", "branch": "main", "force": False})
    validate_args("git_status", {})


@pytest.mark.parametrize(
    "tool,args",
    [
        ("fs_read_file", {}),
        ("fs_read_file", {"path": ""}),
        ("fs_read_file", {"path": "a" * 2000}),
        ("fs_read_file", {"path": "a\x00b"}),
        ("fs_read_file", {"path": "x", "extra": 1}),
        ("fs_read_file", {"path": 123}),
        ("git_push", {"branch": "--force"}),
        ("git_push", {"branch": "main; rm -rf /"}),
        ("git_log", {"max_count": 10**9}),
        ("sql_query", {"sql": "x" * 20000}),
        ("outil_inconnu", {}),
    ],
)
def test_invalid_calls_rejected(tool, args):
    with pytest.raises(SchemaError):
        validate_args(tool, args)


def test_every_schema_forbids_extra_properties():
    assert all(s["additionalProperties"] is False for s in SCHEMAS.values())