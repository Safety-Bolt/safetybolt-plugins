---
name: safetybolt-check
description: Verify SafetyBolt MCP connectivity and read access when asked to check the connection or troubleshoot sign-in.
---

Call SafetyBolt's `list_tenants` separately for `asset-model:read` and
`channel:read`. Report the number of visible tenants for each operation.
Keep tenant identifiers private unless the user asks for them. Stop there.

A successful empty list means no active tenants are visible for that operation.
Treat a tool error as an unknown result. For missing tools, check that the
plugin is enabled and start a new session. For an authentication error, ask
the user to reconnect through Codex. Never request credentials or tokens.
