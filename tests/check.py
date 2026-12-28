"""Verify marketplace wiring and the public Codex client configuration offline."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


market = read(ROOT / ".agents/plugins/marketplace.json")
entry, = market["plugins"]
assert entry["source"]["source"] == "local"
plugin = ROOT / entry["source"]["path"]
manifest = read(plugin / ".codex-plugin/plugin.json")
assert market["name"] == entry["name"] == manifest["name"] == "safetybolt"
assert manifest["version"] == "0.3.4"
ui = manifest["interface"]
assert ui["developerName"] == manifest["author"]["name"]
assert ui["websiteURL"] == manifest["author"]["url"]
assert ui["category"] == entry["category"]
for key in ("logo", "composerIcon"):
    icon = (plugin / ui[key]).resolve()
    assert icon.is_relative_to(plugin.resolve())
    assert icon.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
skill = plugin / manifest["skills"] / "safetybolt-check" / "SKILL.md"
assert skill.read_text().startswith("---\nname: safetybolt-check\ndescription: ")
assert read(plugin / manifest["mcpServers"]) == {
    "mcpServers": {
        "safetybolt": {
            "type": "http",
            "url": "https://api.safety-bolt.com/mcp",
            "scopes": ["mcp:read", "offline_access"],
            "oauth": {
                "client_id": "safetybolt-mcp-codex",
                "callback_url": "http://127.0.0.1:8765/callback",
                "callback_port": 8765,
            },
        }
    }
}

claude, = read(ROOT / ".claude-plugin/marketplace.json")["plugins"]
assert ROOT / claude["source"] == plugin
other = read(plugin / ".claude-plugin/plugin.json")
assert other["name"] == claude["name"] == manifest["name"]
assert other["version"] == manifest["version"]
assert read(plugin / other["mcpServers"])["mcpServers"]["safetybolt"] == {
    "type": "http", "url": "https://api.safety-bolt.com/mcp",
    "oauth": {"clientId": "safetybolt-mcp-claude-code", "callbackPort": 8766},
}
# Both clients must discover the same instructions, including the trigger text.
for client in (manifest, other):
    directory = plugin / client.get("skills", "./skills")
    assert directory.resolve() == (plugin / "skills").resolve()
download = (plugin / "skills/safetybolt-download/SKILL.md").read_text()
assert download.startswith("---\nname: safetybolt-download\ndescription: ")
metadata, instructions = download[4:].split("\n---\n", 1)
for trigger in ("analysis", "visualization", "plots", "Parquet"):
    assert trigger in metadata
for guidance in ("get_channel_history", "get_asset_history", "spot checks", "sensor replacements", "verified file locally"):
    assert guidance in instructions
for item in ("list_assets", "list_export_channels", "includeDescendants", "create_measurement_export", "get_export_status", "cancel_measurement_export", "downloadUrl", "sha256", "bytes", "https://api.safety-bolt.com"):
    assert item in download
for field in ("list_channels", "devices[].deviceId", "deviceAssetId", "installedOn.assetId", "installedOn.name"):
    assert field in instructions
assert "download.py" not in download

# Keep the download instructions aligned with the release in both manifests.
agent = f"SafetyBolt-Export/{manifest['version']}"
assert agent in (ROOT / "README.md").read_text()
prepare, order = instructions.split("3. Call create_measurement_export", 1)
for option in ("curl.exe", "curl", f"--user-agent {agent}", "--config -", "--output", "--write-out"):
    assert option in prepare
polling, transfer = order.split("5. On ready", 1)
for delay in (3, 5, 10, 15):
    assert f"{delay} seconds" in polling
for rule in ("get_export_status", "preparing", "cancel_measurement_export"):
    assert rule in polling
for rule in ("single GET", "HTTP 200", "HTTP 403", "Never reuse a link", "expiresAt"):
    assert rule in transfer

for guidance in ('get_docs', '{"topic":"measurement-export"}', 'device_calibration_revision',
                 'channel_has_value', 'channel_quality', 'measurement_status', 'measurement_quality',
                 'measurement_outcome', 'measurement_error', 'boot_id', 'sequence', 'tenant_id, device_id, sample_id', 'acquisition-timeout'):
    assert guidance in instructions
