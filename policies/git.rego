package mcp.authz

import rego.v1

granted contains "git.read" if {
	input.tool in {"git_status", "git_log"}
	has_scope("git:read")
}

granted contains "git.write" if {
	input.tool in {"git_commit", "git_reset_hard"}
	has_scope("git:write")
}

granted contains "git.push" if {
	input.tool == "git_push"
	has_scope("git:write")
	object.get(input.args, "remote", "origin") == "origin"
}

approval contains "git.force_push" if {
	input.tool == "git_push"
	input.args.force == true
}

approval contains "git.reset_hard" if input.tool == "git_reset_hard"