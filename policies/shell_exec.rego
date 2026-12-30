package mcp.authz

import rego.v1

granted contains "shell.echo" if {
	input.tool == "shell_exec"
	has_scope("shell:exec")
	input.facts.safe_chars == true
	input.facts.argv[0] == "echo"
}

granted contains "shell.noargs" if {
	input.tool == "shell_exec"
	has_scope("shell:exec")
	input.facts.safe_chars == true
	count(input.facts.argv) == 1
	input.facts.argv[0] in {"ls", "pwd", "whoami"}
}