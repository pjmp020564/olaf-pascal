# Guide: Integrating MCP Server into VS Code Extension

This guide demonstrates how to embed an MCP (Model Context Protocol) server within a VS Code extension, making custom tools available to GitHub Copilot and other AI features.

## Overview

The OLAF extension demonstrates a complete MCP server integration pattern that exposes custom tools to GitHub Copilot. This allows Copilot to call extension-specific functionality directly through natural language.

## Architecture

```
┌─────────────────────────────────────────────┐
│         GitHub Copilot / AI Agent           │
└─────────────────┬───────────────────────────┘
                  │ Calls tool
                  ▼
┌─────────────────────────────────────────────┐
│    VS Code Language Model Tools API         │
└─────────────────┬───────────────────────────┘
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
┌──────────────┐    ┌──────────────────┐
│  LM Tool     │    │  MCP Server      │
│  (Direct)    │    │  (Stdio-based)   │
└──────┬───────┘    └────────┬─────────┘
       │                     │
       └──────────┬──────────┘
                  ▼
       ┌─────────────────────┐
       │  Core Functionality │
       │  (timestampUtils)   │
       └─────────────────────┘
```

## Implementation Steps

### Step 1: Create Core Utility Function

First, create the actual functionality that your tool will expose.

**File:** `src/utils/timestampUtils.ts`

```typescript
/**
 * Get current date and time in format: yyyymmdd-hhmmss-xxx
 * where xxx is milliseconds
 * 
 * @returns Formatted timestamp string (e.g., "20251126-143052-123")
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
```

### Step 2: Create LM Tool (Direct Integration)

Create a Language Model Tool that wraps your functionality for direct access.

**File:** `src/lm-tools/timestampTool.ts`

```typescript
import * as vscode from 'vscode';
import { getFormattedTimestamp } from '../utils/timestampUtils';

/**
 * Language Model Tool for timestamp generation
 * This tool can be invoked by GitHub Copilot and other LLM-based features
 */
export class TimestampTool implements vscode.LanguageModelTool<void> {
    async invoke(
        options: vscode.LanguageModelToolInvocationOptions<void>,
        token: vscode.CancellationToken
    ): Promise<vscode.LanguageModelToolResult> {
        
        const timestamp = getFormattedTimestamp();
        
        return new vscode.LanguageModelToolResult([
            new vscode.LanguageModelTextPart(timestamp)
        ]);
    }
}

/**
 * Register the timestamp tool with VS Code's Language Model API
 * This makes it available to GitHub Copilot and other LLM features
 */
export function registerTimestampTool(context: vscode.ExtensionContext): vscode.Disposable {
    const tool = vscode.lm.registerTool(
        'olaf_getTimestamp',  // Tool identifier
        new TimestampTool()
    );
    
    context.subscriptions.push(tool);
    return tool;
}
```

### Step 3: Create Standalone MCP Server

Create a standalone Node.js script that implements the MCP protocol over stdio.

**File:** `src/mcp/timestampServer.js`

```javascript
#!/usr/bin/env node

/**
 * Standalone MCP Server for OLAF Timestamp Tool
 * Implements the Model Context Protocol for GitHub Copilot integration
 */

const readline = require('readline');

// OLAF timestamp format: YYYYMMDD-HHmmss-fff
function getFormattedTimestamp() {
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

// Create readline interface for stdin/stdout
const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

// Handle MCP protocol messages
rl.on('line', (line) => {
    try {
        const request = JSON.parse(line);
        
        // Handle initialize request
        if (request.method === 'initialize') {
            const response = {
                jsonrpc: '2.0',
                id: request.id,
                result: {
                    protocolVersion: '2024-11-05',
                    capabilities: {
                        tools: {}
                    },
                    serverInfo: {
                        name: 'OLAF Timestamp',
                        version: '0.0.2'
                    }
                }
            };
            console.log(JSON.stringify(response));
        }
        
        // Handle list tools request
        else if (request.method === 'tools/list') {
            const response = {
                jsonrpc: '2.0',
                id: request.id,
                result: {
                    tools: [{
                        name: 'get_timestamp',
                        description: 'Returns current date and time in OLAF format (YYYYMMDD-HHmmss-fff)',
                        inputSchema: {
                            type: 'object',
                            properties: {},
                            required: []
                        }
                    }]
                }
            };
            console.log(JSON.stringify(response));
        }
        
        // Handle tool call request
        else if (request.method === 'tools/call') {
            if (request.params.name === 'get_timestamp') {
                const timestamp = getFormattedTimestamp();
                const response = {
                    jsonrpc: '2.0',
                    id: request.id,
                    result: {
                        content: [{
                            type: 'text',
                            text: timestamp
                        }]
                    }
                };
                console.log(JSON.stringify(response));
            } else {
                const response = {
                    jsonrpc: '2.0',
                    id: request.id,
                    error: {
                        code: -32601,
                        message: `Unknown tool: ${request.params.name}`
                    }
                };
                console.log(JSON.stringify(response));
            }
        }
        
        // Unknown method
        else {
            const response = {
                jsonrpc: '2.0',
                id: request.id,
                error: {
                    code: -32601,
                    message: `Unknown method: ${request.method}`
                }
            };
            console.log(JSON.stringify(response));
        }
    } catch (error) {
        console.error('Error processing MCP request:', error);
    }
});

// Handle errors
rl.on('error', (error) => {
    console.error('Readline error:', error);
    process.exit(1);
});

// Keep process alive
process.stdin.resume();
```

### Step 4: Create MCP Server Definition Provider

Create the TypeScript provider that registers the MCP server with VS Code.

**File:** `src/mcp/timestampMcpServer.ts`

```typescript
import * as vscode from 'vscode';
import * as path from 'path';

/**
 * MCP Server Definition Provider for OLAF timestamp tool
 * This makes the timestamp tool available to GitHub Copilot Chat
 */
export function registerTimestampMcpServer(context: vscode.ExtensionContext): vscode.Disposable {
    const provider = vscode.lm.registerMcpServerDefinitionProvider('olaf-timestamp', {
        onDidChangeMcpServerDefinitions: new vscode.EventEmitter<void>().event,
        
        provideMcpServerDefinitions: async () => {
            // Path to the standalone MCP server script
            const serverScriptPath = path.join(context.extensionPath, 'src', 'mcp', 'timestampServer.js');
            
            // Create MCP server definition pointing to our standalone server
            const serverDefinition = new vscode.McpStdioServerDefinition(
                'OLAF Timestamp',
                'node',
                [serverScriptPath],
                {}
            );
            
            return [serverDefinition];
        }
    });
    
    context.subscriptions.push(provider);
    return provider;
}
```

### Step 5: Update package.json

Add the necessary configuration to your extension manifest.

**File:** `package.json`

```json
{
  "name": "your-extension",
  "engines": {
    "vscode": "^1.99.3"
  },
  "enabledApiProposals": [
    "mcpToolDefinitions"
  ],
  "contributes": {
    "mcpServerDefinitionProviders": [
      {
        "id": "olaf-timestamp",
        "label": "OLAF Timestamp Tool"
      }
    ],
    "languageModelTools": [
      {
        "name": "olaf_getTimestamp",
        "displayName": "Get Timestamp",
        "modelDescription": "Returns current date and time in format yyyymmdd-hhmmss-xxx where xxx is milliseconds. Example output: 20251126-143052-123. Use this when you need a formatted timestamp for file naming, logging, or timestamping operations.",
        "tags": [
          "timestamp",
          "datetime",
          "date",
          "time"
        ]
      }
    ]
  }
}
```

### Step 6: Register in Extension Activation

Wire everything up in your main extension file.

**File:** `src/extension.ts`

```typescript
import * as vscode from 'vscode';
import { registerTimestampTool } from './lm-tools/timestampTool';
import { registerTimestampMcpServer } from './mcp/timestampMcpServer';

export function activate(context: vscode.ExtensionContext) {
    // Register LM Tool (direct integration)
    registerTimestampTool(context);
    
    // Register MCP Server (stdio-based)
    registerTimestampMcpServer(context);
    
    console.log('MCP tools registered successfully');
}

export function deactivate() {}
```

## How It Works

### 1. **Direct LM Tool Access**
- GitHub Copilot can call `olaf_getTimestamp` directly
- Fast, in-process execution
- Defined in `languageModelTools` contribution point

### 2. **MCP Server Access**
- Copilot can also access via MCP protocol
- Runs as separate Node.js process
- Communicates via JSON-RPC over stdin/stdout
- Defined in `mcpServerDefinitionProviders` contribution point

### 3. **Tool Discovery**
When Copilot starts:
1. VS Code loads your extension
2. Extension registers both LM tool and MCP server
3. Copilot discovers available tools
4. Tools appear in Copilot's function-calling capabilities

### 4. **Tool Invocation**
When Copilot calls the tool:
1. User asks: "Get me a timestamp"
2. Copilot recognizes the intent
3. Copilot calls `mcp_olaf_timestam_get_timestamp` (via MCP) or `olaf_getTimestamp` (direct)
4. Extension executes the function
5. Returns result to Copilot
6. Copilot incorporates result in response

## Testing Your Tool

### From Command Palette
Create a test command (optional):

```typescript
// src/commands/testTimestampToolCommand.ts
import * as vscode from 'vscode';
import { getFormattedTimestamp } from '../utils/timestampUtils';

export async function testTimestampToolCommand(): Promise<void> {
    const timestamp = getFormattedTimestamp();
    vscode.window.showInformationMessage(`Current timestamp: ${timestamp}`);
}

// Register in extension.ts
vscode.commands.registerCommand('olaf.testTimestamp', testTimestampToolCommand);
```

### From GitHub Copilot Chat
Simply ask Copilot:
- "Get current timestamp"
- "mcp_olaf_timestam_get_timestamp"
- "What's the current timestamp in OLAF format?"

## Key Concepts

### API Proposals
```json
"enabledApiProposals": [
  "mcpToolDefinitions"
]
```
This enables preview APIs needed for MCP integration.

### Tool Naming Convention
- **LM Tool ID**: `olaf_getTimestamp` (camelCase, extension prefix)
- **MCP Tool Name**: `get_timestamp` (snake_case, descriptive)
- **Provider ID**: `olaf-timestamp` (kebab-case, unique identifier)

### Model Description
The `modelDescription` in `package.json` is critical:
- Tells Copilot WHEN to use the tool
- Describes the output format
- Provides examples
- Should be clear and specific

## Adding More Tools

To add another tool, follow the same pattern:

1. **Create utility function** (`src/utils/yourTool.ts`)
2. **Create LM Tool** (`src/lm-tools/yourTool.ts`)
3. **Create MCP Server** (`src/mcp/yourToolServer.js`)
4. **Create Provider** (`src/mcp/yourToolMcpServer.ts`)
5. **Register in package.json**
6. **Register in extension.ts**

## Best Practices

1. **Keep MCP servers simple** - Focus on single responsibility
2. **Use TypeScript for providers** - Better type safety and IDE support
3. **Use JavaScript for MCP servers** - No compilation needed, easier debugging
4. **Provide good descriptions** - Helps Copilot understand when to use the tool
5. **Handle errors gracefully** - Return meaningful error messages
6. **Log appropriately** - Use VS Code output channels for debugging
7. **Test both paths** - Verify both LM Tool and MCP Server work

## Debugging

### Enable Logging
```typescript
const outputChannel = vscode.window.createOutputChannel('OLAF MCP');
outputChannel.appendLine('MCP Server started');
outputChannel.show();
```

### Test MCP Server Directly
```bash
# Run the MCP server manually
node src/mcp/timestampServer.js

# Send test request
{"jsonrpc":"2.0","id":1,"method":"tools/list"}
```

### Check Tool Registration
```typescript
// In extension activation
console.log('Registered tools:', vscode.lm.tools);
```

## Common Issues

### Tool Not Appearing in Copilot
- Check `enabledApiProposals` in package.json
- Verify contribution points are correct
- Ensure extension is activated
- Restart VS Code

### MCP Server Not Responding
- Check Node.js is in PATH
- Verify server script path is correct
- Check for console errors in server
- Test server script independently

### Tool Returns Wrong Results
- Debug the core utility function first
- Add logging to LM Tool and MCP server
- Verify JSON serialization/deserialization

## Resources

- [VS Code Language Model API](https://code.visualstudio.com/api/extension-guides/language-model)
- [Model Context Protocol Specification](https://spec.modelcontextprotocol.io/)
- [VS Code API Proposals](https://github.com/microsoft/vscode/tree/main/src/vscode-dts)

## Example: Complete Tool Flow

```
User: "Get timestamp using mcp_olaf_timestam_get_timestamp"
   ↓
GitHub Copilot detects tool call
   ↓
Copilot invokes MCP server via stdio
   ↓
VS Code spawns: node src/mcp/timestampServer.js
   ↓
MCP server receives JSON-RPC request
   ↓
Server calls getFormattedTimestamp()
   ↓
Returns: "20251126-022741-085"
   ↓
MCP server sends JSON-RPC response
   ↓
Copilot receives result
   ↓
User sees: "20251126-022741-085"
```

## Conclusion

This pattern allows you to:
- ✅ Expose extension functionality to AI agents
- ✅ Maintain clean separation of concerns
- ✅ Support both direct and MCP-based access
- ✅ Enable natural language interaction with your extension
- ✅ Build powerful AI-enhanced developer tools

The OLAF timestamp tool demonstrates a complete, production-ready implementation that you can use as a template for your own MCP integrations.
