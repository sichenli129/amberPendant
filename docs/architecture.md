# Architecture

Dependency direction, system flows, and data roots. Stable structure only:
status lives in `../CURRENT_VERSION.md`, module details in each module README.

## Style

Two programs that meet only at the device protocol (`protocol.md`): the
device (simulator now, ESP32 firmware later) and the bridge. The bridge is a
single-process asyncio application using ports and adapters.

## Dependency direction

```text
channel (WebSocket) ──> conversation (turn flow) ──> contracts
                                                       ^
           claude, mcp_tools, speech  implement these contracts
```

Composition root: `src/amber_bridge/main.py`. It is the only place that
builds concrete implementations; `settings.py` is the only reader of the
environment and `secret.json`.

## Modules

The module list, with each module's layer and responsibility, lives in
`../src/amber_bridge/README.md`. The simulator is described in
`../src/device_sim/README.md`. Each module's contract lives in its own README.

## Flows

A push-to-talk turn:

1. The device sends `button down`, PCM frames, `button up` (channel).
2. The channel hands the audio to the conversation's `TurnRunner`.
3. `TurnRunner` calls SpeechToText (speech), sends the transcript, asks the
   device's Conversation (claude), which may call amber tools (mcp_tools).
4. The answer goes back as text, then as speech (speech) or a haptic buzz,
   depending on the device's `caps`. The device returns to `idle`.

In captions mode, step 3 stops after the transcript.

## Data roots

| Data | Location | Owner |
| --- | --- | --- |
| Conversation history | In memory, per connection; lost on disconnect | claude |
| Long-term memory | The amber memory server (outside this repo) | amber, via mcp_tools |
| Whisper model files | faster-whisper / Hugging Face cache in the user profile | speech |
| Raw audio | Not stored (project rule in `../AGENTS.md`) | — |
