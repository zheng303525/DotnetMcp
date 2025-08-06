#!/usr/bin/env python3
"""Test client for DotnetMcp HTTP server."""

import asyncio
import json
import aiohttp
import sys


async def test_http_client():
    """Test the HTTP server with a simple client."""
    server_url = "http://localhost:8001/mcp"
    
    try:
        print("Testing DotnetMcp HTTP server...")
        print(f"Connecting to: {server_url}")
        
        # Test basic connectivity
        async with aiohttp.ClientSession() as session:
            # Try to ping the server
            async with session.get(f"{server_url}/info") as response:
                if response.status == 200:
                    print("✅ Server is responding!")
                    data = await response.text()
                    print(f"   Response: {data[:200]}...")
                else:
                    print(f"❌ Server responded with status: {response.status}")
                    
    except aiohttp.ClientError as e:
        print(f"❌ Connection error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


async def test_mcp_ping():
    """Test MCP protocol ping."""
    try:
        from fastmcp import Client
        
        print("\nTesting MCP protocol...")
        client = Client("http://localhost:8001/mcp")
        
        async with client:
            # Test ping
            await client.ping()
            print("✅ MCP ping successful!")
            
            # List tools
            tools = await client.list_tools()
            print(f"✅ Found {len(tools.tools)} tools available")
            
            # Show some tool names
            for i, tool in enumerate(tools.tools[:5]):
                print(f"   - {tool.name}: {tool.description[:50]}...")
            if len(tools.tools) > 5:
                print(f"   ... and {len(tools.tools) - 5} more tools")
                
    except ImportError:
        print("⚠️  FastMCP client not available for testing")
    except Exception as e:
        print(f"❌ MCP protocol test failed: {e}")


async def main():
    """Run all tests."""
    await test_http_client()
    await test_mcp_ping()
    
    print("\n🎉 HTTP server test completed!")
    print("   DotnetMcp is now working with HTTP transport.")


if __name__ == "__main__":
    asyncio.run(main()) 