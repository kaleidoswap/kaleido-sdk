"""
Test fixtures for the RLN SDK tests.

Integration tests talk to a running RGB Lightning Node: set RLN_NODE_URL (and
RLN_SECOND_NODE_URL for the tests that need a peer) to run them.
"""

import os
from collections.abc import AsyncIterator

import pytest

from rln_sdk import RlnClient, RlnConfig


@pytest.fixture
def node_url() -> str:
    """URL of the node under test."""
    return os.environ.get("RLN_NODE_URL", "http://localhost:3002")


@pytest.fixture
def config(node_url: str) -> RlnConfig:
    """Basic SDK configuration."""
    return RlnConfig(node_url=node_url)


@pytest.fixture
async def node() -> AsyncIterator[RlnClient]:
    """Client for the node at RLN_NODE_URL; skips the test when it is unset."""
    url = os.environ.get("RLN_NODE_URL")
    if not url:
        pytest.skip("RLN_NODE_URL not set")
    async with RlnClient.create(url, api_key=os.environ.get("RLN_API_KEY")) as client:
        yield client


@pytest.fixture
async def second_node() -> AsyncIterator[RlnClient]:
    """Client for a peer node at RLN_SECOND_NODE_URL; skips the test when it is unset."""
    url = os.environ.get("RLN_SECOND_NODE_URL")
    if not url:
        pytest.skip("RLN_SECOND_NODE_URL not set")
    async with RlnClient.create(url, api_key=os.environ.get("RLN_API_KEY")) as client:
        yield client
