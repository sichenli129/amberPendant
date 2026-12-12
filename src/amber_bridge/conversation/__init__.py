"""Application layer: what happens in one turn (speech -> text -> answer ->
speech). Depends only on `amber_bridge.contracts`."""

from amber_bridge.conversation.turn import TurnRunner

__all__ = ["TurnRunner"]
