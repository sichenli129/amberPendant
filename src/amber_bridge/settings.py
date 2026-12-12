"""Bridge configuration, parsed once at start-up from environment variables
and the gitignored secret.json. Nothing else reads the environment."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODES = ("assistant", "captions")
EFFORTS = ("low", "medium", "high", "xhigh", "max")


@dataclass(frozen=True)
class Settings:
    host: str = "0.0.0.0"
    port: int = 8765
    mode: str = "assistant"
    model: str = "claude-opus-5-5"
    effort: str = "low"
    persona_path: Path = ROOT / "config" / "persona.md"
    mcp_config_path: Path = ROOT / "config" / "mcp_servers.json"
    stt_model: str = "base"
    stt_language: str | None = None
    stt_device: str = "cpu"  # "cuda" needs NVIDIA's CUDA 12 libraries installed
    tts_engine: str | None = None  # None = pick the OS default
    tts_voice: str | None = None
    anthropic_api_key: str | None = None  # None = SDK default (env or `ant auth login`)

    def __post_init__(self) -> None:
        if self.mode not in MODES:
            raise ValueError(f"AMBER_MODE must be one of {MODES}, got {self.mode!r}")
        if self.effort not in EFFORTS:
            raise ValueError(f"AMBER_EFFORT must be one of {EFFORTS}, got {self.effort!r}")
        if self.stt_device not in ("cpu", "cuda", "auto"):
            raise ValueError(f"AMBER_STT_DEVICE must be cpu, cuda or auto, got {self.stt_device!r}")
        if not 0 < self.port < 65536:
            raise ValueError(f"bad port {self.port}")


def _secret_key(root: Path) -> str | None:
    path = root / "secret.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("ANTHROPIC_API_KEY") or None


def load(env: dict[str, str] | None = None, root: Path = ROOT) -> Settings:
    env = dict(os.environ if env is None else env)
    get = lambda k: env.get(k) or None  # noqa: E731 - empty string means unset
    d = Settings()
    return Settings(
        host=get("AMBER_HOST") or d.host,
        port=int(get("AMBER_PORT") or d.port),
        mode=get("AMBER_MODE") or d.mode,
        model=get("AMBER_MODEL") or d.model,
        effort=get("AMBER_EFFORT") or d.effort,
        persona_path=Path(get("AMBER_PERSONA") or d.persona_path),
        mcp_config_path=Path(get("AMBER_MCP_CONFIG") or d.mcp_config_path),
        stt_model=get("AMBER_STT_MODEL") or d.stt_model,
        stt_language=get("AMBER_STT_LANG"),
        stt_device=get("AMBER_STT_DEVICE") or d.stt_device,
        tts_engine=get("AMBER_TTS"),
        tts_voice=get("AMBER_TTS_VOICE"),
        anthropic_api_key=_secret_key(root),
    )
