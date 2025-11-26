# Using the OLAF Extension API

Other VS Code extensions (like GitHub Copilot) can access OLAF's public API.

## Example Usage

```typescript
import * as vscode from 'vscode';

// Get the OLAF extension
const olafExtension = vscode.extensions.getExtension('ppaccaud.olaf-v2');

if (olafExtension) {
    // Activate and get the API
    const olafAPI = await olafExtension.activate();
    
    // Get formatted timestamp: yyyymmdd-hhmmss-xxx
    const timestamp = olafAPI.getTimestamp();
    console.log(timestamp); // e.g., "20251126-143052-123"
    
    // Get version
    const version = olafAPI.getVersion();
    console.log(version); // e.g., "0.0.2"
    
    // Check if installed
    const installed = await olafAPI.isInstalled();
    console.log(installed); // true or false
}
```

## API Reference

### `getTimestamp(): string`
Returns current date and time in format `yyyymmdd-hhmmss-xxx` where xxx is milliseconds.

**Example:** `"20251126-143052-123"`

### `getVersion(): string`
Returns the extension version.

### `isInstalled(): Promise<boolean>`
Checks if OLAF components are installed.

## TypeScript Type Definitions

If you want type safety, copy the `OlafAPI` interface from `src/types/api.ts`:

```typescript
interface OlafAPI {
    getTimestamp(): string;
    getVersion(): string;
    isInstalled(): Promise<boolean>;
}
```
