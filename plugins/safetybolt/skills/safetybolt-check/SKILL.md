---
name: safetybolt-check
description: Verify SafetyBolt MCP read access or help when SafetyBolt sign-in fails or its tools are missing in Codex or Claude Code.
---

Answer in the user's language. Give the next action first on failure.
Never request credentials, tokens or callback URLs. Omit raw protocol errors
and tenant identifiers unless the user requests non-sensitive details.

For the public getting-started guide, call `get_docs` without arguments.
Reading the guide only verifies public access. If the user asks where to
sign in, give the steps below immediately.
For a connection check, call SafetyBolt's `list_tenants` separately with
`operation` set to `asset-model:read` and `channel:read`. Stop on a sign-in
failure. Do not fetch measurements.

- If the plugin is installed but its tools are unavailable, **always give
  the sign-in path first**, even without a 401. In Claude Code use `/mcp`. In Codex Desktop say “Open Settings →
  MCP servers and look for SafetyBolt. If Authenticate is shown, select it
  and finish signing in through your browser.” If the server is missing,
  check the plugin is enabled in this workspace. If already authenticated,
  check the server list with `/mcp`. Retry in a new session. Missing tools
  alone do not establish the cause.
- On a sign-in request (including a tool error with `mcp/www_authenticate`),
  a 401 or an invalid token, explain that data access needs sign-in. Use
  the client’s Connect prompt if offered, otherwise give the steps below.
  Do not retry until sign-in completes.
- For a 403, report denied access and suggest checking the account and
  permissions with the administrator. For timeouts or other failures,
  explain what failed and suggest retrying later. Do not assume a login issue.
- Report each successful count separately. Zero means no active tenants are
  visible for that operation. Report failed or skipped checks as unverified.
  Never claim both checks passed if either failed.

## Sign in

In Claude Code, open `/mcp`, select the SafetyBolt plugin server and authenticate. Retry the check after sign-in. Use the Codex instructions below only in Codex.

In the desktop app, open **Settings → MCP servers**, find **SafetyBolt** and
select **Authenticate**. In the CLI, run `codex mcp login safetybolt` instead.
Complete sign-in in the browser, then run `$safetybolt-check` in a new session.
