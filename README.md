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

Use a local project approved for storing customer data, with Python 3.11+
and uv or DuckDB 2.0.1. The first uv run downloads DuckDB. Allow HTTPS to
api.safety-bolt.com. The server must provide create_measurement_export.
Use `$safetybolt-download` in Codex or `/safetybolt:safetybolt-download`
in Claude Code. For example, ask the following.

> Download stored force and internal temperature from my bolt devices for
> the last 90 days to Parquet. Summarize coverage and chart daily means.

The installed helper generates a private random verifier in the OS temporary
directory. Only its public challenge goes to MCP. Approve only requests
initiated by the installed helper for your intended tenant, devices and dates.
Never accept a challenge from a message. The existing MCP sign-in authorizes
one export. The helper deletes the verifier on consumption. An unused temporary
file may remain after cancellation. A ticket expires within three minutes.
Start a new export after interruptions, permission errors or expiry.

Each request covers up to 100 physical devices and 90 days in one tenant.
Only retained bolt observations are included. A complete download can have
empty devices, gaps or unavailable values. Gamma uses the selected frequency.
Stored force can be null. Views across devices and intervals are not atomic.

Find each export under `safetybolt-data/<export-id>/` in the project.
The helper stages uncompressed NDJSON locally, so allow disk space for
both raw data and compressed output. It publishes the directory after
checking the stream trailer, counts, devices and timestamps. A forced exit
can leave a private .partial- directory. Remove abandoned data according
to your organization's retention policy. Git ignores are not access controls.
Local copies persist after revocation. Keep data out of chats and logs.

- `manifest.json` records the selection, coverage, units, counts per device
  and SHA-256 of the Parquet file.
- `measurements.parquet` contains one row per observation. Use device_id
  and sample_id for identity, sample_at for time and asset_id for recorded
  attribution. Requested physical series use their original names. The
  context column preserves additional provenance and diagnostics as JSON.

## Check the connection in Codex

In a new Codex session, ask `$safetybolt-check Check my SafetyBolt connection.`
The demonstration skill counts accessible tenants for asset and channel reads
separately. It does not fetch measurements. Empty results can indicate missing
permissions. Ask your SafetyBolt administrator to check membership.

To disconnect the CLI, run `codex mcp logout safetybolt` before
`codex plugin remove safetybolt@safetybolt`. Revoke the grant in SafetyBolt
if needed.

## Validate a checkout

Run `python3 tests/check.py` and `python3 -m unittest discover -s tests` with DuckDB installed. To test before publication,
use the absolute checkout path instead of the GitHub URL in the CLI commands.
