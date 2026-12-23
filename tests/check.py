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
assert manifest["version"] == "0.2.1"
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
