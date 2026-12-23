"""Every plugin in the repo declares its licence and ships the licence text.

finalize-skill fills LICENSE from templates/LICENSE-PROPRIETARY (private and Pro)
or templates/LICENSE-LITE (public Lite) and sets "license" in plugin.json to an
SPDX identifier; "LicenseRef-..." means "a custom licence, see the LICENSE file".
"""

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]   # the plugins/ folder
TEMPLATES = REPO / "skill-lifecycle" / "skills" / "finalize-skill" / "templates"


def plugins():
    return sorted(p.parent.parent for p in REPO.glob("*/.claude-plugin/plugin.json"))


@pytest.mark.parametrize("plugin", plugins(), ids=lambda p: p.name)
def test_plugin_declares_and_ships_its_licence(plugin):
    manifest = json.loads((plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert manifest.get("license"), f"{plugin.name}: plugin.json has no license field"
    licence = plugin / "LICENSE"
    assert licence.is_file(), f"{plugin.name}: no LICENSE file"
    text = licence.read_text(encoding="utf-8")
    assert "{{" not in text, f"{plugin.name}: LICENSE still has template placeholders"
    assert "All rights reserved" in text or manifest["license"] != "LicenseRef-Proprietary", (
        f"{plugin.name}: proprietary licence without 'All rights reserved'")


def test_marketplace_plugins_are_all_covered():
    market = json.loads((REPO.parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    names = {p.name for p in plugins()}
    listed = {p["source"].removeprefix("./plugins/") for p in market["plugins"]}
    assert listed <= names, f"listed without plugin.json: {sorted(listed - names)}"


@pytest.mark.parametrize("name", ["LICENSE-PROPRIETARY", "LICENSE-LITE"])
def test_templates_have_placeholders_and_forbid_redistribution(name):
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    assert "{{PRODUCT}}" in text and "{{YEAR}}" in text
    assert "may not redistribute" in text or "may not copy, share, redistribute" in text
