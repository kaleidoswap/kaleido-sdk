// import { describe, it, expect, beforeAll, afterAll, beforeEach } from 'vitest';
// import { createServer, Server, IncomingMessage, ServerResponse } from 'http';
// import { AddressInfo } from 'net';

import { parseRawAmount, toDisplayAmount } from '../src/index.js';
import type { RlnConfig } from '../src/index.js';

// Import error classes and HTTP error mapper
import {
    RlnError,
    APIError,
    NetworkError,
    ValidationError,
    NotFoundError,
    TimeoutError,
    ConfigError,
    mapHttpError,
} from '../src/errors.js';

// ============================================================================
// Error Classes Tests
// ============================================================================

describe('Error Classes', () => {
    describe('RlnError', () => {
        it('should be the base error class', () => {
            const error = new RlnError('TEST_ERROR', 'Test error');
            expect(error).toBeInstanceOf(Error);
            expect(error).toBeInstanceOf(RlnError);
            expect(error.message).toBe('Test error');
            expect(error.name).toBe('RlnError');
        });
    });

    describe('APIError', () => {
        it('should extend RlnError', () => {
            const error = new APIError('API Error', 400);
            expect(error).toBeInstanceOf(RlnError);
            expect(error).toBeInstanceOf(APIError);
        });

        it('should include status code', () => {
            const error = new APIError('Bad request', 400);
            expect(error.statusCode).toBe(400);
            expect(error.code).toBe('API_ERROR');
        });
    });

    describe('NetworkError', () => {
        it('should extend RlnError', () => {
            const error = new NetworkError('Connection failed');
            expect(error).toBeInstanceOf(RlnError);
            expect(error).toBeInstanceOf(NetworkError);
        });
    });

    describe('ValidationError', () => {
        it('should have correct code', () => {
            const error = new ValidationError('Invalid amount');
            expect(error.code).toBe('VALIDATION_ERROR');
        });
    });

    describe('NotFoundError', () => {
        it('should have 404 status', () => {
            const error = new NotFoundError('Asset not found');
            expect(error.statusCode).toBe(404);
            expect(error.code).toBe('NOT_FOUND');
        });
    });

    describe('TimeoutError', () => {
        it('should have correct code', () => {
            const error = new TimeoutError('Request timed out');
            expect(error.code).toBe('TIMEOUT_ERROR');
        });
    });

    describe('ConfigError', () => {
        it('should have correct code', () => {
            const error = new ConfigError('Missing base URL');
            expect(error.code).toBe('CONFIG_ERROR');
        });
    });
});

// ============================================================================
// HTTP Error Mapping Tests
// ============================================================================

describe('mapHttpError', () => {
    it('should map 404 errors to NotFoundError', () => {
        const httpError = {
            status: 404,
            statusText: 'Not Found',
            data: { message: 'Resource not found' },
        };
        const error = mapHttpError(httpError);
        expect(error).toBeInstanceOf(NotFoundError);
        expect(error.statusCode).toBe(404);
    });

    it('should map 400 errors to ValidationError', () => {
        const httpError = {
            status: 400,
            statusText: 'Bad Request',
            data: { message: 'Invalid input' },
        };
        const error = mapHttpError(httpError);
        expect(error).toBeInstanceOf(ValidationError);
    });

    it('should map 500 errors to APIError', () => {
        const httpError = {
            status: 500,
            statusText: 'Internal Server Error',
            data: { message: 'Server error' },
        };
        const error = mapHttpError(httpError);
        expect(error).toBeInstanceOf(APIError);
        expect(error.statusCode).toBe(500);
    });

    it('should map 429 errors to RateLimitError', () => {
        const httpError = {
            status: 429,
            statusText: 'Too Many Requests',
        };
        const error = mapHttpError(httpError);
        expect(error.name).toBe('RateLimitError');
    });

    it('should map timeout errors (408, 504)', () => {
        const error408 = mapHttpError({
            status: 408,
            statusText: 'Request Timeout',
        });
        expect(error408).toBeInstanceOf(TimeoutError);

        const error504 = mapHttpError({
            status: 504,
            statusText: 'Gateway Timeout',
        });
        expect(error504).toBeInstanceOf(TimeoutError);
    });

    it('should use error message from data', () => {
        const httpError = {
            status: 400,
            statusText: 'Bad Request',
            data: { error: 'Custom error message' },
        };
        const error = mapHttpError(httpError);
        expect(error.message).toContain('Custom error message');
    });

    it('should fallback to statusText if no data', () => {
        const httpError = {
            status: 503,
            statusText: 'Service Unavailable',
        };
        const error = mapHttpError(httpError);
        expect(error.message).toContain('Service Unavailable');
    });
});

// ============================================================================
// Utility Function Tests
// ============================================================================

describe('Utility Functions', () => {
    describe('Amount Conversion', () => {
        it('should convert BTC to satoshis correctly', () => {
            expect(parseRawAmount(1.5, 8)).toBe(150000000);
        });

        it('should convert exact string inputs to smallest units correctly', () => {
            expect(parseRawAmount('1.5', 8)).toBe(150000000);
        });

        it('should convert satoshis to BTC correctly', () => {
            expect(toDisplayAmount(150000000, 8)).toBe(1.5);
        });

        it('should handle USDT precision (6 decimals)', () => {
            expect(parseRawAmount(100.5, 6)).toBe(100500000);
        });

        it('should reject excess decimal places', () => {
            expect(() => parseRawAmount(1.234567891, 8)).toThrow(ValidationError);
        });
    });

    describe('BigInt handling', () => {
        it('should handle large amounts as BigInt', () => {
            const largeAmount = BigInt('1000000000000000');
            expect(largeAmount > BigInt(Number.MAX_SAFE_INTEGER)).toBe(false);
            expect(Number(largeAmount)).toBe(1000000000000000);
        });

        it('should convert BigInt to number for display', () => {
            const satoshis = BigInt(150000000);
            const btc = Number(satoshis) / 1e8;
            expect(btc).toBe(1.5);
        });
    });
});

// ============================================================================
// Configuration Tests
// ============================================================================

describe('Configuration', () => {
    it('requires nodeUrl', () => {
        // @ts-expect-error - nodeUrl is required
        const badConfig: RlnConfig = {};
        expect(badConfig.nodeUrl).toBeUndefined();
    });

    it('accepts the optional settings', () => {
        const config: RlnConfig = {
            nodeUrl: 'http://localhost:3001',
            apiKey: 'token',
            timeout: 30,
        };
        expect(typeof config.timeout).toBe('number');
    });
});
