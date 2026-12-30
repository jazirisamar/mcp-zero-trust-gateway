package mcp.authz

import rego.v1

path_ok if {
	input.facts.inside_workspace == true
	input.facts.protected == false
}

granted contains "fs.read" if {
	input.tool in {"fs_read_file", "fs_list_dir"}
	has_scope("fs:read")
	path_ok
}

granted contains "fs.write" if {
	input.tool in {"fs_write_file", "fs_delete_file"}
	has_scope("fs:write")
	path_ok
}

approval contains "fs.delete" if input.tool == "fs_delete_file"