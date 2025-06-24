#!/bin/bash

# SVG Designer - Start Script
# Starts the MCP server for SVG generation

set -e

echo "Starting SVG Designer MCP Server..."

# Check if poetry is available
if ! command -v poetry &> /dev/null; then
    echo "Error: Poetry is not installed. Please install Poetry first."
    echo "Visit: https://python-poetry.org/docs/#installation"
    exit 1
fi

# Install dependencies if needed
if [ ! -d ".venv" ] || [ ! -f "poetry.lock" ]; then
    echo "Installing dependencies..."
    poetry install
fi

# Start the MCP server
echo "Starting server..."
poetry run python mcp_server.py