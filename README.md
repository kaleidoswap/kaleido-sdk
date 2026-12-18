# RLN SDK

Typed Python and TypeScript clients for the [RGB Lightning Node](https://github.com/kaleidoswap/rgb-lightning-node) (rgb-lightning-node, RLN) HTTP API.

| Language   | Package                                                                     | Import                 |
| ---------- | --------------------------------------------------------------------------- | ---------------------- |
| TypeScript | [`@kaleidoswap/rln-sdk`](https://www.npmjs.com/package/@kaleidoswap/rln-sdk) | `@kaleidoswap/rln-sdk` |
| Python     | [`rln-sdk`](https://pypi.org/project/rln-sdk/)                              | `rln_sdk`              |

The SDK version tracks the node API it is generated from: 0.2.x targets RLN **v0.11.0**.

> Coming from `kaleido-sdk`? Its node client lives on here under a new name. The KaleidoSwap
> maker client is not part of this SDK: for the maker's v1 RFQ swaps over RGB Lightning, keep
> `kaleido-sdk` 0.1.23 alongside it.

## Quick Start

### TypeScript

```bash
npm install @kaleidoswap/rln-sdk
```

```typescript
import { RlnClient } from '@kaleidoswap/rln-sdk';

const node = RlnClient.create({ nodeUrl: 'http://localhost:3001' });

const info = await node.getNodeInfo();
const balance = await node.getBtcBalance();
const assets = await node.listAssets();
```

Nostr Wallet Connect (NIP-47) transport, to drive a node through an NWC wallet service:

```typescript
import { NWCClient, createNwcRlnClient } from '@kaleidoswap/rln-sdk/nwc';

const node = createNwcRlnClient(new NWCClient(connectionUri));
```

### Python

```bash
pip install rln-sdk
```

```python
from rln_sdk import RlnClient

node = RlnClient.create(node_url="http://localhost:3001")

info = await node.get_node_info()
balance = await node.get_btc_balance()
```

Both clients take an optional `api_key` / `apiKey` (bearer token, for nodes started with
authentication), a timeout in seconds, a log level and a custom logger.

## Architecture

```text
specs/rgb-lightning-node.yaml   (RLN OpenAPI spec, pinned to an RLN release)
          |
          +--> scripts/generate_python_sdk_models.sh --> python-sdk/rln_sdk/_generated/
          |
          +--> scripts/generate_typescript_types.sh  --> typescript-sdk/src/generated/
```

Each SDK is written natively in its language on top of types generated from the same spec.
Never edit the generated files: update the spec and regenerate them.

## Development

### Prerequisites

- Python 3.11+, uv
- Node.js 18+, pnpm

### Build, test, check

```bash
make build                # Build both SDKs
make test                 # Run all tests
make check                # Format, lint and typecheck both SDKs
make fix                  # Auto-fix format and lint issues
```

### Regenerate types

```bash
make generate-models                          # Regenerate from specs/
RLN_REF=v0.11.0 make regenerate               # Download the spec of an RLN release, then regenerate
```

### Versions

```bash
make versions                       # Show current SDK versions
make sync-version VERSION=0.1.1     # Set the version in both SDKs
```

## License

MIT License. See [LICENSE](./LICENSE).
