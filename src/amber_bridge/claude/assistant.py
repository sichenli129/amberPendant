"""Claude API adapter. One ClaudeConversation per device; tools come from a
ToolProvider (amber memory over MCP)."""

from __future__ import annotations

import datetime as dt
import logging
from typing import Any

import anthropic

from amber_bridge.contracts import ToolProvider

log = logging.getLogger("amber.claude")
MAX_TOOL_ROUNDS = 8
REFUSAL_TEXT = "Sorry, I can't help with that one."
TOO_MANY_STEPS_TEXT = "Sorry, that took too many steps. Try asking again?"


class ClaudeAssistant:
    def __init__(
        self,
        persona: str,
        tools: ToolProvider,
        model: str,
        effort: str,
        api_key: str | None = None,
        client: Any = None,  # tests pass a fake
    ):
        self.persona, self.tools, self.model, self.effort = persona, tools, model, effort
        self.client = client or (
            anthropic.AsyncAnthropic(api_key=api_key) if api_key else anthropic.AsyncAnthropic()
        )

    def new_conversation(self, device_caps: list[str]) -> "ClaudeConversation":
        # Stable system prompt (no timestamps) so prompt caching keeps working.
        system = f"{self.persona}\n\nThe wearable you are running on has: {', '.join(device_caps) or 'unknown'}."
        return ClaudeConversation(self, system)


class ClaudeConversation:
    def __init__(self, owner: ClaudeAssistant, system: str):
        self.o = owner
        self.system = system
        self.messages: list[dict[str, Any]] = []

    async def _create(self):
        kwargs: dict[str, Any] = dict(
            model=self.o.model,
            max_tokens=16000,
            system=self.system,
            messages=self.messages,
            thinking={"type": "adaptive"},
            output_config={"effort": self.o.effort},
            cache_control={"type": "ephemeral"},
        )
        if self.o.tools.tool_defs:
            kwargs["tools"] = self.o.tools.tool_defs
        # Server-side fallback: a declined request is retried on a suitable
        # fallback model inside the same call.
        return await self.o.client.beta.messages.create(
            betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs
        )

    async def respond(self, user_text: str) -> str:
        now = dt.datetime.now().astimezone().strftime("%A %d %B %Y, %H:%M %Z")
        self.messages.append({"role": "user", "content": f"[{now}] {user_text}"})
        for _ in range(MAX_TOOL_ROUNDS):
            response = await self._create()
            # Keep the full content (thinking + tool calls): history stays append-only.
            self.messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "refusal":
                return REFUSAL_TEXT
            if response.stop_reason == "pause_turn":
                continue
            calls = [b for b in response.content if b.type == "tool_use"]
            if response.stop_reason != "tool_use" or not calls:
                return "".join(b.text for b in response.content if b.type == "text").strip()
            results = []
            for call in calls:
                text, is_error = await self.o.tools.call(call.name, call.input or {})
                log.info("tool %s -> %s%s", call.name, "ERROR " if is_error else "", text[:120])
                results.append(
                    {"type": "tool_result", "tool_use_id": call.id, "content": text, "is_error": is_error}
                )
            self.messages.append({"role": "user", "content": results})
        return TOO_MANY_STEPS_TEXT
