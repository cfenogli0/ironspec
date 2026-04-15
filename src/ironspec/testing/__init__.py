"""IronSpec testing utilities - public API.

Provides a parser-agnostic round-trip test harness (D-10) reusable
by Phase 4 SpecKit and any future parser/emitter pair.
"""

from ironspec.testing.round_trip import FieldDiff, RoundTripReport, round_trip_test

__all__ = ["round_trip_test", "RoundTripReport", "FieldDiff"]
