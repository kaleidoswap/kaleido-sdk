/**
 * Print the node's info and balances.
 *
 * Run: NODE_URL=http://localhost:3001 npx tsx examples/node-info.ts
 */
import { RlnClient } from '../src/index.js';

const node = RlnClient.create({ nodeUrl: process.env.NODE_URL ?? 'http://localhost:3001' });

const info = await node.getNodeInfo();
console.log(`pubkey ${info.pubkey}, ${info.num_channels} channels, ${info.num_peers} peers`);

const balance = await node.getBtcBalance(true);
console.log(`vanilla ${balance.vanilla.spendable} sat, colored ${balance.colored.spendable} sat`);

await node.close();
