"""Adapters: SpeechToText (local Whisper) and TextToSpeech (the OS voice)."""

from amber_bridge.speech.os_tts import OsTextToSpeech
from amber_bridge.speech.whisper_stt import WhisperSpeechToText

__all__ = ["OsTextToSpeech", "WhisperSpeechToText"]
