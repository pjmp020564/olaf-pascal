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
        'olaf_getTimestamp',
        new TimestampTool()
    );
    
    context.subscriptions.push(tool);
    return tool;
}
