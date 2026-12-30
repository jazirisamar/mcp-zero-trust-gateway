package mcp.authz

import rego.v1

sql_call(category) if {
	input.tool == "sql_query"
	input.facts.single_statement == true
	input.facts.category == category
}

granted contains "sql.read" if {
	sql_call("read")
	has_scope("sql:read")
}

granted contains "sql.write" if {
	sql_call("write")
	has_scope("sql:write")
}

approval contains "sql.write" if sql_call("write")