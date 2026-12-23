# SafetyBolt for Codex

Explore installations, measurement history and alarms with read-only access.
The plugin connects to SafetyBolt over Streamable HTTP. Each user signs in
with their own account and sees data according to their current permissions.

## Install in a workspace

1. In the workspace admin console, open **Plugins → Marketplaces** and import
   `https://github.com/Safety-Bolt/safetybolt-plugins` from GitHub.
2. Leave the path blank. Use the default branch for daily updates or enter a
   reviewed commit for a fixed version. During PR review, select the PR branch.
3. Review the plugin and make it available to the intended members.
4. In the desktop app, install **SafetyBolt** from the workspace catalog.
   Connect your SafetyBolt account when prompted. Start a new Codex session.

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

## Check the connection

In a new Codex session, ask `$safetybolt-check Check my SafetyBolt connection.`
The demonstration skill counts accessible tenants for asset and channel reads
separately. It does not fetch measurements. Empty results can indicate missing
permissions. Ask your SafetyBolt administrator to check membership.

To disconnect the CLI, run `codex mcp logout safetybolt` before
`codex plugin remove safetybolt@safetybolt`. Revoke the grant in SafetyBolt
if needed.

## Validate a checkout

Run `python3 tests/check.py` from the repository root. To test before publication,
use the absolute checkout path instead of the GitHub URL in the CLI commands.
