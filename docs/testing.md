# Testing

How to verify work. Coverage lives in `../CURRENT_VERSION.md`; the latest
result lives in `../CURRENT_WORKING_STATUS.md`.

## Commands

```bash
python -m pytest
python tools/check_docs.py
```

The default test command spends no money, calls no Claude API, and opens no
microphone or speaker: speech and the Anthropic client are faked
(`tests/fakes.py`), and amber is a tiny local MCP server
(`tests/fake_amber_server.py`).

## Live tests

Tests that use the real Claude API, Whisper, a mic or a speaker are marked
`@pytest.mark.live` and excluded by default. Run them with
`python -m pytest -m live`; each Claude turn costs a fraction of a cent.

Manual field test (the real thing): follow `operations.md` → Run, do one
text turn and one voice turn, and record what happened.

## What each kind of change needs

- Pure logic or policy: unit tests.
- A public interface: contract tests run against every implementation.
- A persistence schema: a migration and migration tests.
- An external channel: parsing, verification, deduplication, and degradation
  tests, plus a field-test plan.
- A change to `protocol.md`: the round-trip test updated on both sides.
- Authorization or privacy: negative tests proving forbidden access fails.
- An optional capability: a boot test with it disabled.

## Recording results

After a change, record in `../CURRENT_WORKING_STATUS.md`: the exact command,
pass/fail, what was not tested, and whether anything ran against real services.
