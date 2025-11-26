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
