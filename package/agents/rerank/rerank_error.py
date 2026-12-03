"""Error raised when every LLM response-format fallback fails to yield valid scores."""

from __future__ import annotations


class RerankError(RuntimeError):
    """Raised when every response-format fallback fails to yield valid scores."""
