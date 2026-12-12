# channel

## Responsibility

Owns the device link: a WebSocket server speaking `../../../docs/protocol.md`,
one `DeviceSession` per connected device. Parses device messages, collects
push-to-talk audio, starts and cancels turns, and implements `DeviceOutput`
so a turn can drive the device. It does not decide what a turn does.

## Public contract

- `serve_devices(host, port, runner, assistant)`: the server, used as
  `async with serve_devices(...)`.
- `PROTOCOL_VERSION` in `ws_server.py`: sent in `hello_ack`; bump it with
  every protocol change.

## Components

- `ws_server.py`: `DeviceSession` (protocol state + `DeviceOutput`) and `serve_devices`.

## Owned configuration, secrets, and data

Host and port come from `Settings`. Holds the current turn's audio in memory
only, and clears it once the turn starts. No secrets.

## Dependencies

`amber_bridge.contracts`, `amber_bridge.conversation`, `websockets`.

## Failure behavior

Bad JSON gets an `error` frame; unknown message types are ignored. A closed
connection cancels the running turn. Sends after the device has gone are
dropped silently.

## Testing

`../../../tests/test_round_trip.py` drives it with the real simulator.

## Disable, replace, remove

Another transport (BLE, serial) would be a sibling channel module that builds
its own sessions and calls the same `TurnRunner`.
