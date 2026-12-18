import { describe, it, expect, vi } from 'vitest';
import { RlnClient, type RlnNodeClient } from '../../src/rln-client.js';
import { APIError, ValidationError } from '../../src/errors.js';

const mockPost = vi.fn();
const transport: RlnNodeClient = { GET: vi.fn(), POST: mockPost };

describe('RlnClient error mapping', () => {
    const client = new RlnClient(undefined, undefined, transport);

    it('defaults to APIError (500) when the response is missing', async () => {
        mockPost.mockResolvedValue({ data: undefined, error: { error: 'boom' } });
        const err = await client.sendBtc({} as never).catch((e: unknown) => e);
        expect(err).toBeInstanceOf(APIError);
        expect((err as APIError).statusCode).toBe(500);
    });

    it('maps a 400 response to ValidationError', async () => {
        mockPost.mockResolvedValue({
            data: undefined,
            error: { error: 'Invalid address' },
            response: { status: 400, statusText: 'Bad Request' } as Response,
        });
        await expect(client.sendBtc({} as never)).rejects.toBeInstanceOf(ValidationError);
    });
});
