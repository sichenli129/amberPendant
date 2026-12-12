"""Whisper falls back to the CPU when the GPU's CUDA libraries are missing."""

from amber_bridge.speech.whisper_stt import WhisperSpeechToText


def test_missing_cublas_falls_back_to_cpu(monkeypatch):
    stt = WhisperSpeechToText(device="auto")
    calls = []

    def fake_run(audio):
        calls.append(stt.device)
        if stt.device != "cpu":
            raise RuntimeError("Library cublas64_12.dll is not found or cannot be loaded")
        return "hello"

    monkeypatch.setattr(stt, "_run", fake_run)
    assert stt._transcribe_sync(b"\x00\x00" * 16000) == "hello"
    assert calls == ["auto", "cpu"] and stt.device == "cpu"
