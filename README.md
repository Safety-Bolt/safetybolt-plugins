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

## Analyze and download measurements

In a local project approved for customer data, try asking either client to plot a series.

> Plot the last month of gamma for bolt A at 1259 Hz.

The shared skill defaults to Parquet for analysis, charts and bulk reads.
For a bolt, it follows the bolt across sensor changes. For a sensor ID, it
looks up the sensor asset with `list_channels` and follows that sensor across
assignments, even when it has no current installation. Ask for the bolt
currently connected to that sensor to select its current target instead.
Both lookups require channel and asset read access in the same tenant.
Use history for spot checks or the latest reading.

To invoke the skill explicitly, use
`$safetybolt-download` in Codex or `/safetybolt:safetybolt-download` in Claude Code.

> Download inductance and internal temperature from the bolts in flange A for
> the last 90 days to Parquet. Summarize coverage and chart daily means.

SafetyBolt prepares the file on the server. Before ordering, the skill
prepares the download and checks for a SHA-256 utility. It prefers `curl.exe`
on Windows and `curl` on macOS and Linux. All downloaders should identify
themselves with `SafetyBolt-Export/0.3.4`. A default Python urllib request
may receive HTTP 403. Check the client and permissions before ordering again.

The first status check runs after 3 seconds. While the file is preparing,
the delays increase to 5, 10 and then 15 seconds. The first ready response
starts the link lifetime. The agent downloads immediately.
Allow api.safety-bolt.com. No Python, uv, database, or client-side conversion
is needed for the download. Analysis software is your choice.

The MCP response includes a secret bearer URL. Anyone with the URL can use
it first, including anyone with access to current tool traces. It expires
within 60 seconds and permits one GET. Keep the URL out of reports, logs
and shared chats. Prefer the dashboard for workspaces that record sensitive
tool arguments. Request a fresh export if the transfer fails. Confirm the file
size and SHA-256 before use. Local copies remain after access is revoked.

Choose registered assets with list_assets and discover measurements with
list_export_channels. Both asset-model:read and channel:read are required.
For a bolt, select the bolt asset and follow its installed channels across
sensor replacements. Keep installation_id and device_asset_id for tracing
changes. Select the sensor asset when following the sensor itself.
Include current structural descendants for a group. Each job covers up to
100 assets, 90 days and two million channel samples in one tenant.

To stop an export, ask the agent to call cancel_measurement_export with
the original tenantId and exportId. This revokes the link and releases quota.
Stopping the host itself may leave the job running until its 15-minute deadline.
Cancellation cannot recall data the client has received.

Each Parquet row represents one channel sample. Group by asset_id, channel_id
and unit. Use sample_at for UTC time, value for numbers and value_json for
selected-frequency gamma. device_id identifies the source. recorded_asset_id
and installation_id preserve original attribution where available. The same
sample_id may appear on several channels and on both a sensor and a target.
Missing values stay null. Archives, state history and full sweeps are excluded.

## Inspect an export

Ask either client to explain the file or call `get_docs` with
`{"topic":"measurement-export"}` for the public Parquet column and code guide.
In `asset-channel-sample-v2`, check `channel_has_value` for presence and
`channel_quality` for any assessment specific to that reading. Keep available
temperatures even when gamma failed. The previous `status`, `outcome` and
`quality` columns now have a `measurement_` prefix. They and `measurement_error`
describe the event. Optional source metadata includes `device_calibration_revision`,
`boot_id` and `sequence`.
Count distinct samples per device when comparing acquisition outcomes
across channels. For example, one failed reading on five channels counts once.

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
