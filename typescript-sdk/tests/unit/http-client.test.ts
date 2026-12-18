/**
 * Unit Tests - HTTP Client
 *
 * Tests the node HTTP client built on openapi-fetch
 */

import { describe, it, expect } from 'vitest';
import { HttpClient } from '../../src/http-client.js';
import { ConfigError, TimeoutError } from '../../src/errors.js';

async function captureAuthorization(apiKey?: string): Promise<string | null> {
    const originalFetch = globalThis.fetch;
    let capturedAuth: string | null = null;
    globalThis.fetch = async (input) => {
        capturedAuth = (input as Request).headers.get('authorization');
        return new Response('{}', { status: 200 });
    };
    try {
        const client = new HttpClient({ nodeUrl: 'https://node.example.com', apiKey });
        await client.node.GET('/nodeinfo');
        return capturedAuth;
    } finally {
        globalThis.fetch = originalFetch;
    }
}

describe('HttpClient', () => {
    it('creates the node client from nodeUrl', () => {
        const client = new HttpClient({ nodeUrl: 'https://node.example.com' });
        expect(client.node).toBeDefined();
    });

    it('refuses a missing nodeUrl', () => {
        expect(() => new HttpClient({ nodeUrl: '' })).toThrow(ConfigError);
    });

    it('sends apiKey as a bearer token', async () => {
        expect(await captureAuthorization('node-jwt')).toBe('Bearer node-jwt');
    });

    it('sends no Authorization header without apiKey', async () => {
        expect(await captureAuthorization()).toBeNull();
    });

    it('raises TimeoutError when fetch exceeds the configured timeout', async () => {
        const originalFetch = globalThis.fetch;
        globalThis.fetch = async (_input, init) =>
            await new Promise<Response>((_resolve, reject) => {
                init?.signal?.addEventListener('abort', () =>
                    reject(new DOMException('Aborted', 'AbortError')),
                );
            });

        try {
            const client = new HttpClient({ nodeUrl: 'https://node.example.com', timeout: 5 });
            await expect(
                client.node.POST('/unlock', {
                    body: {
                        password: 'secret',
                        ldk_chain_sync: { mode: 'TransactionSync' } as never,
                        indexer_url: 'http://localhost',
                        announce_addresses: [],
                    },
                }),
            ).rejects.toBeInstanceOf(TimeoutError);
        } finally {
            globalThis.fetch = originalFetch;
        }
    });
});
