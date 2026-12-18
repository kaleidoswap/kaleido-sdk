import type { LogLevel, LogLevelName, SdkLogger } from '../logging.js';

export interface RlnConfig {
    /** Base URL of the RGB Lightning Node API (e.g. http://localhost:3001). */
    nodeUrl: string;
    /** Bearer token for the node API, when the node requires authentication. */
    apiKey?: string;
    /** Request timeout in seconds (default: 30). */
    timeout?: number;
    /** Log level. Defaults to `LogLevel.SILENT`. */
    logLevel?: LogLevel | LogLevelName;
    /** Custom logger (console, Winston, Pino, etc.). */
    logger?: SdkLogger;
}
