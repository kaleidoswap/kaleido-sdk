/**
 * HTTP client for the RGB Lightning Node API
 *
 * Type-safe wrapper using openapi-fetch for automatic type inference
 */

import createClient from 'openapi-fetch';
import type { Middleware } from 'openapi-fetch';
import type { paths as nodePaths } from './generated/node-types.js';
import { ConfigError, TimeoutError } from './errors.js';
import { createLogger, LogState } from './logging.js';

export interface HttpClientConfig {
    /** Base URL of the RGB Lightning Node API (e.g. http://localhost:3001). */
    nodeUrl: string;
    /** Bearer token for the node API, when the node requires authentication. */
    apiKey?: string;
    /** Request timeout in milliseconds. */
    timeout?: number;
}

function _createLoggingMiddleware(state: LogState): Middleware {
    const log = createLogger('http', state);
    const _startTimes = new WeakMap<Request, number>();

    return {
        onRequest({ request }) {
            _startTimes.set(request, Date.now());
            try {
                const url = new URL(request.url);
                log.debug('%s %s', request.method, url.pathname + url.search);
            } catch {
                log.debug('%s %s', request.method, request.url);
            }
            return undefined;
        },

        onResponse({ request, response }) {
            const start = _startTimes.get(request);
            _startTimes.delete(request);
            const latency = start !== undefined ? `${Date.now() - start}ms` : '?ms';

            let pathname: string;
            try {
                pathname = new URL(request.url).pathname;
            } catch {
                pathname = request.url;
            }

            const summary = `${request.method} ${pathname} → ${response.status} (${latency})`;

            if (response.ok) {
                log.info(summary);
            } else {
                log.warn('%s %s', summary, response.statusText);
            }
            return undefined;
        },
    };
}

function _createFetchWithTimeout(timeoutMs?: number): typeof fetch | undefined {
    if (!timeoutMs || timeoutMs <= 0) {
        return undefined;
    }

    return async (input, init) => {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
        const signal = init?.signal
            ? AbortSignal.any([init.signal, controller.signal])
            : controller.signal;

        try {
            return await fetch(input, { ...init, signal });
        } catch (error) {
            if (controller.signal.aborted && !init?.signal?.aborted) {
                throw new TimeoutError(`Request timeout after ${timeoutMs}ms`);
            }
            throw error;
        } finally {
            clearTimeout(timeoutId);
        }
    };
}

export class HttpClient {
    private readonly nodeClient: ReturnType<typeof createClient<nodePaths>>;

    constructor(config: HttpClientConfig, logState: LogState = new LogState()) {
        if (!config.nodeUrl) {
            throw new ConfigError('Node API not configured. Provide "nodeUrl".');
        }
        this.nodeClient = createClient<nodePaths>({
            baseUrl: config.nodeUrl,
            headers: config.apiKey ? { Authorization: `Bearer ${config.apiKey}` } : undefined,
            fetch: _createFetchWithTimeout(config.timeout),
        });
        this.nodeClient.use(_createLoggingMiddleware(logState));
    }

    get node() {
        return this.nodeClient;
    }

    async close(): Promise<void> {
        // openapi-fetch uses the global fetch implementation, so there are no
        // per-client sockets or handles to dispose here.
    }
}
