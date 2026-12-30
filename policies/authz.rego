package mcp.authz

import rego.v1

default decision := {
	"allow": false,
	"reason": "no rule allows this call (default deny)",
	"requires_approval": false,
}

decision := {
	"allow": true,
	"reason": concat(",", sort(granted)),
	"requires_approval": count(approval) > 0,
} if {
	count(granted) > 0
}

has_scope(scope) if scope in input.identity.scopes