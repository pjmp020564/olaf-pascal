#!/bin/bash

# Build script for Code Mapper

echo "Building Code Mapper standalone binary..."

# Check if PyInstaller is installed
if ! command -v pyinstaller &> /dev/null; then
    echo "PyInstaller not found. Installing..."
    pip install pyinstaller
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Build with PyInstaller
echo "Building binary with PyInstaller..."
pyinstaller code-mapper.spec

# Check if build was successful
if [ -f "dist/code-mapper" ] || [ -f "dist/code-mapper.exe" ]; then
    echo ""
    echo "✅ Build successful!"
    echo ""
    echo "Binary location:"
    ls -lh dist/code-mapper* 2>/dev/null || ls -lh dist/code-mapper.exe 2>/dev/null
    echo ""
    echo "Test it with:"
    echo "  ./dist/code-mapper --help"
    echo ""
else
    echo "❌ Build failed!"
    exit 1
fi
