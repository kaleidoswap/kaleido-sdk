# RLN SDK for Python

[![pypi package](https://img.shields.io/pypi/v/rln-sdk?label=pypi%20package)](https://pypi.org/project/rln-sdk/)

Typed async Python client for the [RGB Lightning Node](https://github.com/kaleidoswap/rgb-lightning-node) API: wallet, BTC and RGB assets on-chain, Lightning channels and payments, swaps. Request and response models are generated from the node's OpenAPI spec.

## Installation

```bash
pip install rln-sdk
```

Requires Python 3.11+.

## Quick start

```python
import asyncio
from rln_sdk import RlnClient

async def main():
    async with RlnClient.create("http://localhost:3001") as node:
        info = await node.get_node_info()
        print(info.pubkey, info.num_channels)

        balance = await node.get_btc_balance(skip_sync=True)
        print(balance.vanilla.spendable, balance.colored.spendable)

asyncio.run(main())
```

`RlnClient.create()` options:

| Option | Default | |
|---|---|---|
| `node_url` | required | Node API URL |
| `api_key` | `None` | Bearer token, for nodes started with authentication |
| `timeout` | `30` | Request timeout in seconds |
| `max_retries` | `0` | Retries on timeouts, network errors and 5xx. Node calls are not idempotent (a retried payment can pay twice): only enable for reads |
| `log_level` | `logging.WARNING` | Level of the `rln_sdk` loggers |

## Models

Every request and response model is importable from the package root:

```python
from rln_sdk import AssetSchema, OpenChannelRequest, SendPaymentRequest
```

## Errors

All errors derive from `RlnError` and carry `code`, `status_code` and the raw `response_body`:

```python
from rln_sdk import NotFoundError, RlnError, ValidationError

try:
    await node.get_payment(...)
except NotFoundError:
    ...
except RlnError as e:
    print(e.code, e.status_code, e)
```

## Amounts

```python
from rln_sdk import parse_raw_amount, to_display_amount

parse_raw_amount("1.5", precision=8)   # 150000000
to_display_amount(150000000, precision=8)  # 1.5
```

## Logging

The SDK never configures handlers. Use the standard `logging` module:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
node = RlnClient.create("http://localhost:3001", log_level=logging.DEBUG)
```

Loggers: `rln_sdk` (root), `rln_sdk.http`, `rln_sdk.rln`.

## Development

```bash
uv sync --extra dev
uv run pytest tests/ -m "not integration"
```

Live tests against a node: `RLN_NODE_URL=http://localhost:3001 uv run pytest tests/integration`.
