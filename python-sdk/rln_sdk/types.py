"""
RLN SDK configuration.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass


@dataclass
class RlnConfig:
    """
    RLN client configuration.

    Attributes:
        node_url: URL of the RGB Lightning Node API (e.g. http://localhost:3001)
        api_key: Optional bearer token, for nodes started with authentication
        timeout: Request timeout in seconds (default: 30)
        max_retries: Retry attempts on timeouts, network errors and 5xx responses
            (default: 0). Node calls are not idempotent (a retried `send_btc` or
            `send_payment` can pay twice), so only enable retries for reads.
        log_level: Python logging level for the SDK loggers (default: logging.WARNING).
            Accepts integer constants (logging.DEBUG, ...) or their names ('DEBUG', ...).
            The application configures handlers and output destinations.
    """

    node_url: str
    api_key: str | None = None
    timeout: float = 30.0
    max_retries: int = 0
    log_level: int | str = logging.WARNING


__all__ = ["RlnConfig"]
