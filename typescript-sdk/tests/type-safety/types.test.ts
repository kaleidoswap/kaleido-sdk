/**
 * Type Safety Tests
 *
 * Mostly compile-time checks of the public types
 */

import { describe, it, expect } from 'vitest';
import { RlnClient, AssetSchema } from '../../src/index.js';
import type {
    AssetBFA,
    AssetNIA,
    LinkRequest,
    NodeInfoResponse,
    RlnConfig,
} from '../../src/index.js';

describe('Type Safety', () => {
    it('creates a typed client from RlnConfig', () => {
        const config: RlnConfig = { nodeUrl: 'http://localhost:3001', timeout: 5 };
        const client = RlnClient.create(config);
        expect(typeof client.getNodeInfo).toBe('function');
        expect(typeof client.link).toBe('function');
    });

    it('exposes the RLN v0.11 schemas', () => {
        const bfa: Partial<AssetBFA> = { asset_id: 'rgb:x', ticker: null };
        const nia: Partial<AssetNIA> = { asset_id: 'rgb:y', ticker: 'USDT' };
        const link: LinkRequest = { asset_id: 'rgb:x', linked_to_contract: 'rgb:y' } as LinkRequest;
        const info: Partial<NodeInfoResponse> = { pubkey: '02ab' };
        expect([bfa, nia, link, info]).toHaveLength(4);
        expect(AssetSchema.Bfa).toBe('Bfa');
    });
});
