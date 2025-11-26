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
        
        // Handle list tools request
        if (request.method === 'tools/list') {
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
        
        // Handle initialize request
        else if (request.method === 'initialize') {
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
        
        // Handle other requests
        else {
            const response = {
                jsonrpc: '2.0',
                id: request.id,
                error: {
                    code: -32601,
                    message: `Method not found: ${request.method}`
                }
            };
            console.log(JSON.stringify(response));
        }
    } catch (error) {
        console.error(JSON.stringify({
            jsonrpc: '2.0',
            id: null,
            error: {
                code: -32700,
                message: 'Parse error: ' + error.message
            }
        }));
    }
});

// Handle process termination
process.on('SIGTERM', () => {
    process.exit(0);
});

process.on('SIGINT', () => {
    process.exit(0);
});
