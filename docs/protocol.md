# Device protocol (v1)

The only home of the device ↔ bridge contract. Why it looks like this:
`decisions/0001-device-link-websocket-pcm.md`. Changing it: see the project
rules in `../AGENTS.md`.

The device (simulated now, ESP32 later) is a thin I/O core. All thinking happens
on the bridge. The device connects to the bridge over **WebSocket on Wi‑Fi**:

    ws://<laptop-ip>:8765/device

Two kinds of frames:

* **Text frames** carry one JSON object with a `type` field (control + captions).
* **Binary frames** carry raw audio: **PCM signed 16‑bit little‑endian, mono, 16 000 Hz**.
  That is what an I2S MEMS mic on an ESP32‑S3 produces with no extra work, and what
  an I2S amp (MAX98357A) plays directly. Keep each frame ≤ 4096 bytes (128 ms).

## Device → bridge

| type        | fields                                              | when |
|-------------|-----------------------------------------------------|------|
| `hello`     | `device_id`, `fw`, `caps` (list), `audio` `{rate,bits,channels}` | first frame after connecting |
| `button`    | `action`: `"down"` or `"up"`                         | push‑to‑talk button pressed / released |
| *(binary)*  | PCM chunk                                            | only between `button down` and `button up` |
| `text`      | `text`                                               | debug: typed input instead of speech |
| `ping`      | –                                                    | keep‑alive, optional |

`caps` are strings such as `"mic"`, `"speaker"`, `"button"`, `"haptic"`, `"led"`,
`"camera"`, `"display"`. The bridge adapts to what the device says it has
(e.g. no speaker → captions/haptics only).

## Bridge → device

| type          | fields                         | meaning |
|---------------|--------------------------------|---------|
| `hello_ack`   | `session`, `protocol`: 1       | connection accepted |
| `state`       | `value`: `idle` \| `listening` \| `thinking` \| `speaking` | drive an LED / haptic |
| `transcript`  | `text`                         | what the bridge heard (usable as live captions) |
| `reply`       | `text`                         | Claude's answer as text (for a display or log) |
| `haptic`      | `pattern`: e.g. `"short"`, `"double"`, `"long"` | buzz the motor if the device has one |
| `audio_start` | `rate`, `bits`, `channels`     | speech audio follows as binary frames |
| *(binary)*    | PCM chunk                      | play it |
| `audio_end`   | –                              | end of speech audio |
| `error`       | `message`                      | something failed; device should go back to `idle` |
| `pong`        | –                              | answer to `ping` |

## A normal turn

    device                         bridge
      | -- hello ------------------> |
      | <----------------- hello_ack |
      | -- button down ------------> |
      | <------- state: listening -- |
      | == PCM, PCM, PCM ==========> |
      | -- button up --------------> |
      | <-------- state: thinking -- |
      | <------ transcript: "..." -- |      speech-to-text
      | <----------- reply: "..." -- |      Claude (+ amber memory tools)
      | <-------- state: speaking -- |
      | <----------- audio_start --- |
      | <== PCM, PCM, PCM ========== |      text-to-speech
      | <------------- audio_end --- |
      | <------------ state: idle -- |

## Rules for both sides

* Unknown message types are ignored, so either side can add optional messages.
* `button down` while amber is thinking or speaking cancels that turn
  (barge-in); the bridge sends `audio_end` and `state: idle`.
* After any `error`, the bridge always sends `state: idle`.
