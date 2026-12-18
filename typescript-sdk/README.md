# RLN SDK — TypeScript / JavaScript

[![npm package](https://img.shields.io/npm/v/@kaleidoswap/rln-sdk?label=npm%20package)](https://www.npmjs.com/package/@kaleidoswap/rln-sdk)

Typed client for the [RGB Lightning Node](https://github.com/kaleidoswap/rgb-lightning-node) HTTP API.
0.1.x targets RLN v0.11.0.

## Install

```bash
npm install @kaleidoswap/rln-sdk
# or: pnpm add @kaleidoswap/rln-sdk
```

## Usage

```typescript
import { RlnClient } from '@kaleidoswap/rln-sdk';

const node = RlnClient.create({
    nodeUrl: 'http://localhost:3001',
    apiKey: process.env.RLN_TOKEN, // only for nodes started with authentication
    timeout: 30, // seconds
});

const info = await node.getNodeInfo();
const balance = await node.getBtcBalance();
const channels = await node.listChannels();
```

All request and response types are exported from the package root (`NodeInfoResponse`,
`AssetBFA`, `LinkRequest`, ...), and errors extend `RlnError` (`APIError`, `ValidationError`,
`NotFoundError`, `TimeoutError`, ...).

### Nostr Wallet Connect

```typescript
import { NWCClient, createNwcRlnClient } from '@kaleidoswap/rln-sdk/nwc';

const node = createNwcRlnClient(new NWCClient(connectionUri));
const info = await node.getNodeInfo();
```

Only the methods the wallet service exposes over NWC are available on this transport.

## Development

```bash
pnpm install
pnpm generate:types   # regenerate src/generated/ from ../specs/rgb-lightning-node.yaml
pnpm test:unit
pnpm build
```
