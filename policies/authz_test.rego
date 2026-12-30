package mcp.authz_test

import rego.v1

import data.mcp.authz

call(tool, scopes, facts) := {"identity": {"scopes": scopes}, "tool": tool, "args": {}, "facts": facts}

ok_path := {"inside_workspace": true, "protected": false}

test_default_deny if {
	not authz.decision.allow with input as call("unknown", ["fs:read"], {})
}

test_read_allowed if {
	authz.decision.allow with input as call("fs_read_file", ["fs:read"], ok_path)
}

test_outside_denied if {
	not authz.decision.allow with input as call("fs_read_file", ["fs:read"], {"inside_workspace": false, "protected": false})
}

test_read_scope_cannot_write if {
	not authz.decision.allow with input as call("fs_write_file", ["fs:read"], ok_path)
}

test_delete_needs_approval if {
	authz.decision.requires_approval with input as call("fs_delete_file", ["fs:write"], ok_path)
}
shell(argv) := call("shell_exec", ["shell:exec"], {"safe_chars": true, "argv": argv})

test_echo_allowed if {
	authz.decision.allow with input as shell(["echo", "ok"])
}

test_ls_allowed if {
	authz.decision.allow with input as shell(["ls"])
}

test_ls_with_arg_denied if {
	not authz.decision.allow with input as shell(["ls", ".."])
}

test_rm_denied if {
	not authz.decision.allow with input as shell(["rm", "-rf", "."])
}

test_ddl_denied if {
	not authz.decision.allow with input as call("sql_query", ["sql:write"], {"single_statement": true, "category": "other"})
}