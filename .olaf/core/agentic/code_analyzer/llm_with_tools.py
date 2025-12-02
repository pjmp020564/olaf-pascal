#!/usr/bin/env python3
"""
Tool-Enabled LLM Caller

Supports multi-turn conversations where the LLM can call tools
to gather information before providing a final answer.
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional
from llm_tools import RefactoringTools


def call_llm_with_tools(
    message: str,
    tools: RefactoringTools,
    max_turns: int = 10,
    vendor: str = "copilot",
    family: str = "claude-sonnet-4.5"
) -> Dict[str, Any]:
    """
    Call LLM with tool support, handling multi-turn tool use.
    
    Returns:
        {
            "final_response": str,  # The final text response
            "tool_calls": List[Dict],  # All tool calls made
            "turns": int  # Number of turns taken
        }
    """
    
    conversation = []
    tool_calls_made = []
    
    # Add initial message
    conversation.append({
        "role": "user",
        "content": message
    })
    
    for turn in range(max_turns):
        print(f"\n{'='*80}")
        print(f"Turn {turn + 1}/{max_turns}")
        print(f"{'='*80}")
        
        # Prepare request
        request_body = {
            "messages": conversation,
            "vendor": vendor,
            "family": family,
            "tools": tools.get_tool_definitions()
        }
        
        # Call LLM
        response = _call_api(request_body)
        
        if not response:
            return {
                "error": "API call failed",
                "tool_calls": tool_calls_made,
                "turns": turn + 1
            }
        
        # Check if LLM wants to use tools
        if "tool_use" in response or "tool_calls" in response:
            # Extract tool calls (format may vary by API)
            tool_calls = response.get("tool_calls", response.get("tool_use", []))
            
            if not isinstance(tool_calls, list):
                tool_calls = [tool_calls]
            
            print(f"\n🔧 LLM requested {len(tool_calls)} tool(s):")
            
            # Execute each tool
            tool_results = []
            for tool_call in tool_calls:
                tool_name = tool_call.get("name", tool_call.get("function", {}).get("name"))
                tool_input = tool_call.get("input", tool_call.get("arguments", {}))
                
                if isinstance(tool_input, str):
                    tool_input = json.loads(tool_input)
                
                print(f"   - {tool_name}({json.dumps(tool_input, indent=6)})")
                
                # Execute tool
                result = tools.execute_tool(tool_name, tool_input)
                tool_results.append({
                    "tool_call_id": tool_call.get("id", f"call_{len(tool_calls_made)}"),
                    "tool_name": tool_name,
                    "result": result
                })
                
                tool_calls_made.append({
                    "tool": tool_name,
                    "input": tool_input,
                    "result": result
                })
                
                print(f"   ✅ Result: {json.dumps(result, indent=6)[:200]}...")
            
            # Add assistant's tool use and tool results to conversation
            conversation.append({
                "role": "assistant",
                "content": response.get("content", ""),
                "tool_calls": tool_calls
            })
            
            conversation.append({
                "role": "user",  # Tool results come as user message
                "content": json.dumps(tool_results, indent=2)
            })
            
            # Continue loop - LLM will respond with more tools or final answer
            continue
        
        else:
            # No tool use - this is the final response
            final_text = response.get("response", response.get("content", str(response)))
            
            print(f"\n✅ Final response received")
            
            return {
                "final_response": final_text,
                "tool_calls": tool_calls_made,
                "turns": turn + 1
            }
    
    # Max turns reached
    return {
        "error": f"Max turns ({max_turns}) reached without final response",
        "tool_calls": tool_calls_made,
        "turns": max_turns
    }


def _call_api(request_body: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Call the localhost:3000 API"""
    import os
    import tempfile
    
    # Create temp file in Windows-accessible location
    temp_dir = Path("/mnt/c/tmp")
    temp_dir.mkdir(exist_ok=True)
    temp_file = temp_dir / f"temp_prompt_{os.getpid()}.json"
    
    try:
        # Write request
        with open(temp_file, 'w', encoding='utf-8') as f:
            json.dump(request_body, f)
        
        # Convert path for PowerShell
        wsl_path = str(temp_file.absolute())
        if wsl_path.startswith('/mnt/c/'):
            win_path = 'C:' + wsl_path[6:]
        else:
            win_path = wsl_path
        
        # Call API via PowerShell
        ps_command = f"""
        $body = Get-Content -Path '{win_path}' -Raw
        $response = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -ContentType 'application/json; charset=utf-8' -Body $body
        [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
        $response | ConvertTo-Json -Depth 10
        """.strip()
        
        result = subprocess.run(
            ["powershell.exe", "-Command", ps_command],
            capture_output=True,
            text=False,
            timeout=300  # 5 minutes
        )
        
        if temp_file.exists():
            temp_file.unlink()
        
        if result.returncode != 0:
            stderr = result.stderr.decode('utf-8', errors='replace')
            print(f"\n❌ PowerShell Error: {stderr}")
            return None
        
        # Decode response
        try:
            output = result.stdout.decode('utf-8', errors='replace').strip()
        except Exception as e:
            print(f"Decoding error: {e}")
            output = result.stdout.decode('utf-8', errors='ignore').strip()
        
        if not output:
            return None
        
        # Parse JSON response
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            # Might be plain text response
            return {"response": output}
        
    except subprocess.TimeoutExpired:
        print("\n❌ API call timed out after 5 minutes")
        return None
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return None
    finally:
        if temp_file.exists():
            temp_file.unlink()


if __name__ == "__main__":
    # Example: Refactor a file with tool access
    workspace = "/mnt/c/Users/ppaccaud/coderepos/genai.olaf/vscode-extension"
    tools = RefactoringTools(workspace)
    
    message = """
I need to understand the InstallationManager class before refactoring it.

Please:
1. Read the installationManager.ts file
2. Get its tree-sitter structure to see all methods
3. Check what other files import it
4. Then provide a summary of what you learned
"""
    
    result = call_llm_with_tools(message, tools, max_turns=10)
    
    print("\n\n" + "="*80)
    print("FINAL RESULT")
    print("="*80)
    print(f"Turns: {result.get('turns')}")
    print(f"Tool calls: {len(result.get('tool_calls', []))}")
    print(f"\nResponse:\n{result.get('final_response', result.get('error'))}")
