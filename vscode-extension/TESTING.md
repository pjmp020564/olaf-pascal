# Testing the OLAF Extension

## 1. Load the Extension in VS Code

Press `F5` to launch the Extension Development Host.

## 2. Test the Extension API

Open Developer Tools in the Extension Development Host:
- **Help > Toggle Developer Tools**

Paste this in the Console:

\`\`\`javascript
(async () => {
    const ext = vscode.extensions.getExtension('ppaccaud.olaf-v2');
    const api = await ext.activate();
    
    console.log('Timestamp:', api.getTimestamp());
    console.log('Version:', api.getVersion());
    console.log('Installed:', await api.isInstalled());
})();
\`\`\`

Expected output:
\`\`\`
Timestamp: 20251126-143052-123
Version: 0.0.2
Installed: false
\`\`\`

## 3. Test the LM Tool (GitHub Copilot)

In the Extension Development Host, ask GitHub Copilot:

> "Use the olaf timestamp tool to get the current time"

or

> "Get me a timestamp in the format yyyymmdd-hhmmss-xxx"

Copilot should invoke the `olaf_getTimestamp` tool and return the formatted timestamp.

## 4. Check Tool Registration

In the Extension Development Host console:

\`\`\`javascript
vscode.lm.tools.forEach(tool => {
    if (tool.name.includes('olaf')) {
        console.log('Found:', tool.name);
    }
});
\`\`\`

You should see: `olaf_getTimestamp`
