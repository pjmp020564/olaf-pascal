/**
 * Utility functions for timestamp generation
 */

/**
 * Get current date and time in format: yyyymmdd-hhmmss-xxx
 * where xxx is milliseconds
 * 
 * @returns Formatted timestamp string (e.g., "20251126-143052-123")
 * 
 * @example
 * ```typescript
 * const timestamp = getFormattedTimestamp();
 * console.log(timestamp); // "20251126-143052-123"
 * ```
 */
export function getFormattedTimestamp(): string {
    const now = new Date();
    
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const seconds = String(now.getSeconds()).padStart(2, '0');
    
    const milliseconds = String(now.getMilliseconds()).padStart(3, '0');
    
    return `${year}${month}${day}-${hours}${minutes}${seconds}-${milliseconds}`;
}
