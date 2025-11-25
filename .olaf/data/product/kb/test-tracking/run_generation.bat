@echo off
cd /d "C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\core\agentic\straf-cli"
start /LOW /B "C:\Users\ppaccaud\AppData\Local\Programs\Python\Python313\python.exe" cli.py doc-external --root "C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\core\scripts\olaf" --output "C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\data\product\kb\test-tracking" --no-branch > "C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\data\product\kb\test-tracking\generation.log" 2>&1
