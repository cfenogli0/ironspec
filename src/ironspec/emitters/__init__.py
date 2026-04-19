"""IronSpec emitter package - public API."""

from ironspec.emitters.gsd import EmitResult, emit_gsd
from ironspec.emitters.speckit import emit_speckit

__all__ = ["emit_gsd", "emit_speckit", "EmitResult"]
