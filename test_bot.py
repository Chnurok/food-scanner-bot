import json
from pathlib import Path

import pytest
from telegram.error import BadRequest

import bot


@pytest.fixture
def temp_profiles_path(tmp_path, monkeypatch):
    path = tmp_path / "profiles.json"
    monkeypatch.setattr(bot, "PROFILES_FILE", str(path))
    return path


def test_validate_config_reports_missing_values(monkeypatch):
    monkeypatch.setattr(bot, "BOT_TOKEN", "")
    monkeypatch.setattr(bot, "ANTHROPIC_KEY", "")
    monkeypatch.setattr(bot, "AI_MODEL", "")

    errors = bot.validate_config(bot.get_config())

    assert errors == [
        "TELEGRAM_BOT_TOKEN is required",
        "ANTHROPIC_API_KEY is required",
        "ANTHROPIC_MODEL is required",
    ]


def test_load_profiles_returns_empty_dict_for_invalid_json(temp_profiles_path):
    temp_profiles_path.write_text("{broken", encoding="utf-8")

    assert bot.load_profiles() == {}


def test_save_profile_persists_utf8_payload(temp_profiles_path):
    profile = {"name": "Ира", "goals": ["🥗 Похудение"], "allergies": "арахис"}

    bot.save_profile(123, profile)

    saved = json.loads(temp_profiles_path.read_text(encoding="utf-8"))
    assert saved["123"] == profile


def test_profile_to_text_includes_only_present_fields():
    text = bot._profile_to_text({"name": "Ира", "goals": ["🥗 Похудение"], "conditions": "диабет"})

    assert "Имя: Ира" in text
    assert "Цели: 🥗 Похудение" in text
    assert "Состояние здоровья: диабет" in text
    assert "Аллергии" not in text


class DummyMessage:
    def __init__(self, fail_markdown=False):
        self.fail_markdown = fail_markdown
        self.calls = []

    async def edit_text(self, text, parse_mode=None):
        self.calls.append({"text": text, "parse_mode": parse_mode})
        if self.fail_markdown and parse_mode is not None:
            raise BadRequest("Can't parse entities")


@pytest.mark.asyncio
async def test_send_analysis_reply_falls_back_to_plain_text():
    message = DummyMessage(fail_markdown=True)

    await bot.send_analysis_reply(message, "bad * markdown")

    assert message.calls == [
        {"text": "bad * markdown", "parse_mode": bot.ParseMode.MARKDOWN},
        {"text": "bad * markdown", "parse_mode": None},
    ]
