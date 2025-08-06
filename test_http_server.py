#!/usr/bin/env python3
"""Test script for DotnetMcp HTTP server."""

import asyncio
import subprocess
import time
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from dotnet_mcp_server.main import main
from dotnet_mcp_server.server import DotnetMcpServer


def test_http_server():
    """Test the HTTP server functionality."""
    try:
        # Create and configure the server
        server = DotnetMcpServer(
            name="Test Dotnet MCP Server",
            dotnet_exe_path=None,  # Use system dotnet
            default_working_directory=None  # Use current directory
        )
        
        print("Testing DotnetMcp HTTP Server...")
        print("Starting server on http://0.0.0.0:8001")
        print("Press Ctrl+C to stop the server")
        
        # Run the server with HTTP transport
        server.run(
            transport="http",
            host="0.0.0.0",
            port=8001
        )
        
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    test_http_server() 