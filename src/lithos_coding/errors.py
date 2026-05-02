"""Exception hierarchy for lithos-coding.

All package-raised exceptions derive from :class:`LithosCodingError` so callers
can catch a single base type. Exceptions are surfaced as informative MCP tool
errors rather than crashing the server (see NFR-3 in the requirements doc).
"""

from __future__ import annotations


class LithosCodingError(Exception):
    """Base class for all lithos-coding exceptions."""


class ConfigError(LithosCodingError):
    """Raised when required configuration is missing or invalid."""


class LithosUnreachableError(LithosCodingError):
    """Raised when the configured ``LITHOS_URL`` cannot be reached."""


class TaskNotFoundError(LithosCodingError):
    """Raised when a task lookup (by ID or fragment) returns no match."""


class AmbiguousTaskError(LithosCodingError):
    """Raised when a fuzzy task lookup matches more than one open task."""
