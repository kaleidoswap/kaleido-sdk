/**
 * RGB Lightning Node SDK - TypeScript/JavaScript
 *
 * Typed client for the rgb-lightning-node HTTP API.
 *
 * @example
 * ```typescript
 * import { RlnClient } from '@kaleidoswap/rln-sdk';
 * import type { NodeInfoResponse } from '@kaleidoswap/rln-sdk';
 *
 * const node = RlnClient.create({ nodeUrl: 'http://localhost:3001' });
 * const info: NodeInfoResponse = await node.getNodeInfo();
 * ```
 */

export { RlnClient } from './rln-client.js';
export type { RlnNodeClient } from './rln-client.js';
export { HttpClient } from './http-client.js';
export type { HttpClientConfig } from './http-client.js';
export type { RlnConfig } from './types/config.js';
export * from './node-types-ext.js';

export {
    LogLevel,
    applyLogLevel,
    setComponentLogLevel,
    setLogger,
    logLevelName,
    StreamLogger,
} from './logging.js';

export type {
    LogLevel as LogLevelValue,
    LogLevelName,
    SdkLogger,
    StreamLogFormatter,
    WritableStream,
    LogState,
} from './logging.js';

export { parseRawAmount, toDisplayAmount } from './utils/index.js';

export {
    RlnError,
    APIError,
    NetworkError,
    ValidationError,
    TimeoutError,
    NotFoundError,
    ConfigError,
    RateLimitError,
    mapHttpError,
    assertResponse,
} from './errors.js';

/** Version of this SDK package. */
export const SDK_VERSION = '0.1.0';
