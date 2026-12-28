from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRANSLATIONS_DIR = (
    ROOT
    / "custom_components"
    / "deerma_humidifier_jsq5"
    / "translations"
)


def _load_translation(language: str) -> dict:
    path = TRANSLATIONS_DIR / f"{language}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_config_and_options_translations_are_complete() -> None:
    for language in ("en", "ru"):
        translations = _load_translation(language)

        user_step = translations["config"]["step"]["user"]
        assert set(user_step["data"]) == {"host", "token", "poll_interval"}
        assert set(user_step["data_description"]) == {
            "host",
            "token",
            "poll_interval",
        }

        options_step = translations["options"]["step"]["init"]
        assert options_step["data"]["poll_interval"]
        assert options_step["data_description"]["poll_interval"]
        assert options_step["title"]
        assert options_step["description"]

        assert set(translations["config"]["error"]) == {
            "cannot_connect",
            "invalid_token",
            "wrong_model",
        }
        assert "already_configured" in translations["config"]["abort"]


def test_manifest_and_hacs_metadata_are_valid() -> None:
    manifest_path = ROOT / "custom_components" / "deerma_humidifier_jsq5" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))

    assert manifest["domain"] == "deerma_humidifier_jsq5"
    assert manifest["version"] == "0.1.4"
    assert manifest["iot_class"] == "local_polling"
    assert "python-miio>=0.5.12" in manifest["requirements"]
    assert hacs["name"] == manifest["name"]


def test_readme_uses_correct_water_tank_semantics() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Water Tank Removed" in readme
    assert "Water Tank Detected" not in readme
    assert "Water Shortage" in readme
    assert "binary sensor" not in readme.lower()
