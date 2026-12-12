# speech

## Responsibility

Implements SpeechToText and TextToSpeech. Speech-to-text runs locally with
faster-whisper; text-to-speech uses the operating system's own voice. All audio
in and out is PCM s16le mono 16 kHz.

## Public contract

- `WhisperSpeechToText(model_size, language, device)` → `await transcribe(pcm) -> str`
- `OsTextToSpeech(engine, voice)` → `enabled`, `await synthesize(text) -> pcm`

## Components

- `whisper_stt.py`: Whisper speech-to-text; ignores clips under 0.3 s.
- `os_tts.py`: Windows SAPI (pyttsx3), macOS `say`, Linux espeak; resamples to 16 kHz.

## Owned configuration, secrets, and data

`AMBER_STT_MODEL`, `AMBER_STT_LANG`, `AMBER_STT_DEVICE` (default `cpu`), `AMBER_TTS`, `AMBER_TTS_VOICE` through
`Settings`. The Whisper model is downloaded to the user's model cache on first
use. Audio is never written anywhere except a temporary file for TTS, deleted
right away.

## Dependencies

`amber_bridge.contracts`, `numpy`, `faster-whisper`, `pyttsx3` on Windows.

## Failure behavior

If Whisper on a GPU fails because CUDA libraries are missing, it reloads on
the CPU and retries once. Other errors propagate to the turn's error boundary. `AMBER_TTS=none` disables
speech output; the device then gets text and a haptic buzz.

## Testing

Faked in `../../../tests/fakes.py`; real engines are covered only by manual
field tests (`../../../docs/testing.md`).

## Disable, replace, remove

Cloud speech services would be sibling adapters implementing the same
contracts, chosen in `../main.py`.
