---
name: safetybolt-check
description: Verify SafetyBolt MCP read access or help when SafetyBolt sign-in fails or its tools are missing in Codex.
---

Answer in the user's language. Give the next action first on failure.
Never request credentials, tokens or callback URLs. Omit raw protocol errors
and tenant identifiers unless the user requests non-sensitive details.

If the user asks where to sign in, give the steps below immediately.
For a connection check, call SafetyBolt's `list_tenants` separately with
`operation` set to `asset-model:read` and `channel:read`. Stop on a sign-in
failure. Do not fetch measurements.

- If the plugin is installed but its tools are unavailable, **always give
  the sign-in path first**, even without a 401. For example, “Open Settings →
  MCP servers and look for SafetyBolt. If Authenticate is shown, select it
  and finish signing in through your browser.” If the server is missing,
  check the plugin is enabled in this workspace. If already authenticated,
  check the server list with `/mcp`. Retry in a new session. Missing tools
  alone do not establish the cause.
- For a 401, invalid token or explicit login request, explain that SafetyBolt
  needs sign-in and give the steps below. Do not retry until sign-in completes.
- For a 403, report denied access and suggest checking the account and
  permissions with the administrator. For timeouts or other failures,
  explain what failed and suggest retrying later. Do not assume a login issue.
- Report each successful count separately. Zero means no active tenants are
  visible for that operation. Report failed or skipped checks as unverified.
  Never claim both checks passed if either failed.

## Sign in

In the desktop app, open **Settings → MCP servers**, find **SafetyBolt** and
select **Authenticate**. In the CLI, run `codex mcp login safetybolt` instead.
Complete sign-in in the browser, then run `$safetybolt-check` in a new session.
