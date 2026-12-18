"""Logging support for rln_sdk.

Library logging policy (Python Logging HOWTO + PEP 391):
- A single NullHandler is installed at the root 'rln_sdk' logger so
  that by default no output is produced.
- This library NEVER calls logging.basicConfig() or adds any non-NullHandler.
- Users configure output in their own application code.

Child loggers are retrieved by internal modules via get_logger().
The log level is set once at client creation via apply_log_level().
"""

from __future__ import annotations

import logging

# Root logger for the entire package.
_root = logging.getLogger("rln_sdk")
_root.addHandler(logging.NullHandler())


def get_logger(name: str) -> logging.Logger:
    """Return the child logger 'rln_sdk.<name>'.

    Args:
        name: Sub-logger component, e.g. 'http', 'rln'.

    Returns:
        A Logger whose parent (and effective level source) is
        'rln_sdk' unless overridden by the application.
    """
    return logging.getLogger(f"rln_sdk.{name}")


def apply_log_level(level: int | str) -> None:
    """Set the effective level on the root 'rln_sdk' logger.

    Called by RlnClient.create() / RlnClient.from_config() using the value from
    RlnConfig.log_level.  Applications that want finer control should
    configure the loggers themselves after client creation.

    Args:
        level: A logging-module integer constant (e.g. logging.DEBUG) or
               its string equivalent ('DEBUG', 'INFO', 'WARNING', ...).
    """
    _root.setLevel(level)
