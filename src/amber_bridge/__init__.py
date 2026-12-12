"""amberPendant bridge: the laptop side of the wearable.

The device streams audio over the link in docs/protocol.md; the bridge turns it
into text, asks Claude (with amber memory tools), and sends speech back.
Composition root: `amber_bridge.main`.
"""
