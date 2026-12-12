# conversation

## Responsibility

Owns what happens in one turn, independent of transport and vendors: speech
to text, send the transcript, ask the device's conversation, send the answer,
then speak it or buzz depending on the device's capabilities. Owns the
`captions` mode (transcript only). Does not know about WebSockets, Claude, or
Whisper.

## Public contract

- `TurnRunner(stt, tts, mode)`
- `await runner.run(out, conversation, caps, audio=..., text=...)`: always
  ends with `out.state("idle")`.

## Components

- `turn.py`: `TurnRunner`.

## Owned configuration, secrets, and data

`mode` from `Settings`. No data, no secrets.

## Dependencies

`amber_bridge.contracts` only.

## Failure behavior

Any exception in a turn is logged and sent to the device as `error`, then the
device returns to `idle` (error boundary). Empty or unintelligible audio sends
a `double` haptic. Cancellation (barge-in) is not caught.

## Testing

`../../../tests/test_round_trip.py`: captions mode and empty-audio tests use
a recording fake `DeviceOutput`.

## Disable, replace, remove

This is the bridge's core; replace behavior by passing different adapters,
not by editing callers.
