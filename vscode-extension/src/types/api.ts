/**
 * Public API interface exposed by the OLAF extension
 * Other extensions can use this API to interact with OLAF
 */
export interface OlafAPI {
    /**
     * Get current date and time in format: yyyymmdd-hhmmss-xxx
     * where xxx is milliseconds
     * 
     * @returns Formatted timestamp string (e.g., "20251126-143052-123")
     */
    getTimestamp(): string;

    /**
     * Get extension version
     */
    getVersion(): string;

    /**
     * Check if OLAF is installed
     */
    isInstalled(): Promise<boolean>;
}
