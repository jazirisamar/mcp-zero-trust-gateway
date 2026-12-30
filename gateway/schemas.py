"""JSON Schema strict par outil (additionalProperties=false, longueurs bornées)."""
from jsonschema import Draft202012Validator

_PATH = {"type": "string", "minLength": 1, "maxLength": 1024, "pattern": r"^[^\x00]+$"}
# Pas de '-' en première position : évite l'injection d'option (ex. branch="--force").
_REFNAME = {
    "type": "string", "minLength": 1, "maxLength": 100,
    "pattern": r"^[A-Za-z0-9._][A-Za-z0-9._/-]*$",
}


def _obj(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties,
            "required": required, "additionalProperties": False}


SCHEMAS: dict[str, dict] = {
    "fs_read_file": _obj({"path": _PATH}, ["path"]),
    "fs_write_file": _obj(
        {"path": _PATH, "content": {"type": "string", "maxLength": 1_000_000}},
        ["path", "content"],
    ),
    "fs_list_dir": _obj({"path": _PATH}, ["path"]),
    "fs_delete_file": _obj({"path": _PATH}, ["path"]),
    "git_status": _obj({}, []),
    "git_log": _obj({"max_count": {"type": "integer", "minimum": 1, "maximum": 100}}, []),
    "git_commit": _obj({"message": {"type": "string", "minLength": 1, "maxLength": 500}}, ["message"]),
    "git_push": _obj(
        {"remote": _REFNAME, "branch": _REFNAME, "force": {"type": "boolean"}}, []
    ),
    "git_reset_hard": _obj({"ref": _REFNAME}, []),
    "sql_query": _obj({"sql": {"type": "string", "minLength": 1, "maxLength": 10_000}}, ["sql"]),
    "shell_exec": _obj({"command": {"type": "string", "minLength": 1, "maxLength": 2000}}, ["command"]),
}

_VALIDATORS = {name: Draft202012Validator(schema) for name, schema in SCHEMAS.items()}


class SchemaError(Exception):
    pass


def validate_args(tool: str, args: dict) -> None:
    """Lève SchemaError si l'outil est inconnu (deny par défaut) ou si args est invalide."""
    validator = _VALIDATORS.get(tool)
    if validator is None:
        raise SchemaError(f"no schema for tool '{tool}' (deny by default)")
    errors = sorted(validator.iter_errors(args), key=lambda e: list(e.path))
    if errors:
        e = errors[0]
        where = ".".join(str(p) for p in e.path) or "<root>"
        raise SchemaError(f"invalid arguments at {where}: {e.validator} constraint failed")