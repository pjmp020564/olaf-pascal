import * as vscode from 'vscode';

/**
 * Command that uses an LLM to invoke the timestamp tool
 * This demonstrates how to programmatically ask an LLM to use your registered tool
 */
export async function testTimestampToolCommand(): Promise<void> {
    try {
        // Find our timestamp tool
        const timestampTool = vscode.lm.tools.find(tool => tool.name === 'olaf_getTimestamp');
        
        if (!timestampTool) {
            vscode.window.showErrorMessage('❌ Timestamp tool NOT found. Make sure extension is activated.');
            return;
        }

        vscode.window.showInformationMessage('🤖 Asking LLM to use timestamp tool...');

        // Select a language model (prefer gpt-4o for tool support)
        const [model] = await vscode.lm.selectChatModels({
            vendor: 'copilot',
            family: 'gpt-4o'
        });

        if (!model) {
            vscode.window.showErrorMessage('❌ No language model available. Make sure GitHub Copilot is installed and signed in.');
            return;
        }

        // Create messages asking the LLM to use the tool
        const messages = [
            vscode.LanguageModelChatMessage.User(
                'Use the olaf_getTimestamp tool to get the current timestamp. Return ONLY the timestamp value, nothing else.'
            )
        ];

        // Send request WITH tools enabled
        const response = await model.sendRequest(messages, {
            justification: 'Testing OLAF timestamp tool',
            tools: [timestampTool]  // Explicitly provide the tool
        }, new vscode.CancellationTokenSource().token);

        // Collect the response
        let result = '';
        let toolCalls: vscode.LanguageModelToolCallPart[] = [];
        
        for await (const part of response.stream) {
            if (part instanceof vscode.LanguageModelTextPart) {
                result += part.value;
            } else if (part instanceof vscode.LanguageModelToolCallPart) {
                toolCalls.push(part);
            }
        }

        // Show results
        const output = vscode.window.createOutputChannel('OLAF Timestamp Test');
        output.clear();
        output.appendLine('=== OLAF Timestamp Tool Test ===\n');
        output.appendLine(`Tool registered: ✅ ${timestampTool.name}`);
        output.appendLine(`Model used: ${model.vendor}/${model.family}`);
        output.appendLine(`\nTool calls made: ${toolCalls.length}`);
        
        if (toolCalls.length > 0) {
            output.appendLine('\n✅ SUCCESS! LLM called the timestamp tool:');
            for (const call of toolCalls) {
                output.appendLine(`  - Tool: ${call.name}`);
                output.appendLine(`  - Call ID: ${call.callId}`);
                output.appendLine(`  - Input: ${JSON.stringify(call.input)}`);
            }
        } else {
            output.appendLine('\n⚠️ LLM did not call the tool (but tool is available)');
        }
        
        if (result) {
            output.appendLine(`\nLLM Response: ${result}`);
        }
        
        output.show();
        vscode.window.showInformationMessage(
            toolCalls.length > 0 
                ? '✅ Tool invoked successfully! Check Output panel.' 
                : '⚠️ Tool available but not called. Check Output panel.'
        );

    } catch (error: any) {
        vscode.window.showErrorMessage(`Error: ${error.message}`);
        console.error('Timestamp tool test error:', error);
    }
}
