# device_sim

## Responsibility

Pretends to be the ESP32 so the whole experience can be tried before hardware
exists: the laptop mic stands in for the I2S microphone, the laptop speaker
for the amp, the Enter key for the button, and the terminal for the LED and
haptic motor. Speaks exactly `../../docs/protocol.md`, so real firmware can
replace it without bridge changes.

## Public contract

The `amber-device-sim` command (`python -m device_sim`):

- no flags: push-to-talk with the mic (Enter to start, Enter to stop)
- `--text`: type instead of talking
- `--wav FILE`: send one recording, print the answer, exit (used by tests)
- `--caps mic,button,haptic`: announce different hardware
- `--url ws://HOST:8765`, `--device-id`, `--no-audio-out`

## Components

- `cli.py`: argument parsing, connection, the three modes, printing device events.
- `audio_io.py`: `Mic` and `Speaker` on sounddevice.

## Owned configuration, secrets, and data

Command-line flags only. No secrets. Stores nothing.

## Dependencies

`websockets`, `numpy`, `sounddevice` (imported only when the mic or speaker
is used). Never imports `amber_bridge`: the protocol is the only link.

## Failure behavior

If no audio output device is available it prints a note and continues with
text only. Connection errors end the program with the error.

## Testing

`../../tests/test_round_trip.py` runs it as a subprocess in `--wav` mode.

## Disable, replace, remove

Replaced by firmware on the real board; keep it for demos and tests.
