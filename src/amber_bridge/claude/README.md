# claude

## Responsibility

Implements the Assistant/Conversation contract on the Claude API. Keeps one
conversation history per device connection, offers the ToolProvider's tools
to Claude, and runs the tool loop. Does not know where tools come from.

## Public contract

- `ClaudeAssistant(persona, tools, model, effort, api_key=None, client=None)`
- `assistant.new_conversation(device_caps)` → object with `await respond(text) -> str`

## Components

- `assistant.py`: `ClaudeAssistant`, `ClaudeConversation`.

## Owned configuration, secrets, and data

Model and effort from `Settings`; the API key from `secret.json` if present,
otherwise the SDK's own resolution (`ANTHROPIC_API_KEY` or `ant auth login`).
Requests use adaptive thinking, the server-side refusal fallback
(`fallbacks="default"`), and automatic prompt caching; the system prompt holds
no timestamps so the cache stays valid. History is in memory only.

## Dependencies

`amber_bridge.contracts` (ToolProvider), `anthropic`.

## Failure behavior

A refusal returns a short spoken apology. More than 8 tool rounds returns a
"try again" sentence. API errors propagate to the turn's error boundary.
History is append-only, including thinking blocks.

## Testing

`../../../tests/test_round_trip.py` with `FakeAnthropic` from
`../../../tests/fakes.py`. No test calls the real API by default.

## Disable, replace, remove

`AMBER_MODE=captions` runs the bridge without it. Another model provider
would be a sibling adapter implementing the same contract.
