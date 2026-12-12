"""Settings parsing: defaults, overrides, validation, secret.json."""

import json

import pytest

from amber_bridge.settings import load


def test_defaults(tmp_path):
    s = load({}, root=tmp_path)
    assert (s.mode, s.model, s.effort, s.port) == ("assistant", "claude-opus-5-5", "low", 8765)
    assert s.anthropic_api_key is None


def test_overrides_and_secret(tmp_path):
    (tmp_path / "secret.json").write_text(json.dumps({"ANTHROPIC_API_KEY": "k"}))
    s = load({"AMBER_MODE": "captions", "AMBER_PORT": "9000"}, root=tmp_path)
    assert (s.mode, s.port, s.anthropic_api_key) == ("captions", 9000, "k")


def test_bad_mode_fails_at_start(tmp_path):
    with pytest.raises(ValueError):
        load({"AMBER_MODE": "party"}, root=tmp_path)


def test_stt_device_defaults_to_cpu_and_is_validated(tmp_path):
    assert load({}, root=tmp_path).stt_device == "cpu"
    with pytest.raises(ValueError):
        load({"AMBER_STT_DEVICE": "gpu"}, root=tmp_path)
