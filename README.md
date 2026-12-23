# SafetyBolt for Codex and Claude Code

Explore installations, measurement history and alarms with read-only access.
The plugin connects to SafetyBolt over Streamable HTTP. Each user signs in
with their own account and sees data according to their current permissions.

## Install in a Codex workspace

1. In the workspace admin console, open **Plugins → Marketplaces** and import
   `https://github.com/Safety-Bolt/safetybolt-plugins` from GitHub.
2. Leave the path blank. Use the default branch for daily updates or enter a
   reviewed commit for a fixed version. During PR review, select the PR branch.
3. Review the plugin and make it available to the intended members.
4. In the desktop app, install **SafetyBolt** from the workspace catalog.
5. In a new session, ask for the getting-started guide with `get_docs`.
   This public tool needs no sign-in. To test data access, run `$safetybolt-check`.
   If the plugin offers **Connect**, use it.
   Otherwise open **Settings → MCP servers** in the desktop app and select
   **Authenticate** next to **SafetyBolt**. Complete sign-in in your browser.
6. After signing in, start a new Codex session and rerun `$safetybolt-check`.

If the plugin is installed but its tools are unavailable, check **Settings →
MCP servers → SafetyBolt** first. If you see **Authenticate**, complete step 5.
If SafetyBolt is missing, confirm the plugin is enabled in this workspace.
If already signed in, check the server list with `/mcp` in a new session.
See [OpenAI's desktop MCP guide](https://learn.chatgpt.com/docs/extend/mcp).

Imported MCP plugins can be desktop-only. See
[OpenAI's import guide](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

## Install with Codex CLI

As an alternative to workspace installation, use a recent Codex CLI.
If you already configured a server called `safetybolt` manually, back up
your configuration and disable the duplicate entry before testing.

```sh
codex plugin marketplace add https://github.com/Safety-Bolt/safetybolt-plugins
codex plugin add safetybolt@safetybolt
codex mcp login safetybolt
```

Complete sign-in in your browser. The public client uses PKCE and a loopback
callback on port 8765. It requests `mcp:read` for reads and `offline_access`
for session renewal. Keep credentials and callback URLs out of chats and logs.

## Install in Claude Code

In Claude Code run the following commands.

```text
/plugin marketplace add Safety-Bolt/safetybolt-plugins
/plugin install safetybolt@safetybolt
/reload-plugins
/mcp
```

Select the SafetyBolt plugin server and authenticate in your browser. The
public Claude Code client uses the localhost callback on port 8766. Ask
`/safetybolt:safetybolt-check` to verify access. Use a recent Claude Code
release. See [Claude Code OAuth setup](https://code.claude.com/docs/en/mcp).

## Download observations

Use a local project approved for storing customer data. Ask
`$safetybolt-download` in Codex or `/safetybolt:safetybolt-download` in Claude Code.

> Download stored force and internal temperature from my bolt devices for
> the last 90 days to Parquet. Summarize coverage and chart daily means.

SafetyBolt prepares the file on the server. The agent chooses an available
HTTPS downloader and SHA-256 tool, for example curl and shasum or PowerShell.
Allow api.safety-bolt.com. No Python, uv, database, or client-side conversion
is needed for the download. Analysis software is your choice.

The MCP response includes a secret bearer URL. Anyone with the URL can use
it first, including anyone with access to current tool traces. It expires
within 60 seconds and permits one GET. Keep the URL out of reports, logs
and shared chats. Prefer the dashboard for workspaces that record sensitive
tool arguments. Request a fresh export if the transfer fails. Confirm the file
size and SHA-256 before use. Local copies remain after access is revoked.

Each job covers up to 100 physical devices and 90 days in one tenant. Retained
bolt observations can have gaps or unavailable values. One row represents
one observation across the selected physical series. Use device_id and
sample_id for identity, sample_at for time, asset_id and installation_id
for attribution. Context contains diagnostic and provenance JSON. Stored
force may be null. Gamma covers the selected frequency. Archives and full
frequency sweeps are excluded. Revision bounds are per device and interval.

## Check the connection in Codex

In a new Codex session, ask `$safetybolt-check Check my SafetyBolt connection.`
The demonstration skill counts accessible tenants for asset and channel reads
separately. It does not fetch measurements. Empty results can indicate missing
permissions. Ask your SafetyBolt administrator to check membership.

To disconnect the CLI, run `codex mcp logout safetybolt` before
`codex plugin remove safetybolt@safetybolt`. Revoke the grant in SafetyBolt
if needed.

## Validate a checkout

Run `python3 tests/check.py`. To test before publication,
use the absolute checkout path instead of the GitHub URL in the CLI commands.
