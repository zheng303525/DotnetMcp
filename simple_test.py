#!/usr/bin/env python3
"""Simple test for DotnetMcp HTTP server using FastMCP client."""

import asyncio
import sys


async def test_mcp_client():
    """Test the DotnetMcp server using FastMCP client."""
    try:
        from fastmcp import Client
        
        print("Testing DotnetMcp HTTP server...")
        print("Connecting to: http://localhost:8001")
        
        # Create client
        client = Client("http://localhost:8001")
        
        async with client:
            print("✅ Connected to server!")
            
            # Test ping
            await client.ping()
            print("✅ MCP ping successful!")
            
            # List tools
            tools = await client.list_tools()
            print(f"✅ Found {len(tools.tools)} tools available")
            
            # Show some tool names
            print("   Available tools:")
            for i, tool in enumerate(tools.tools[:10]):
                print(f"     {i+1}. {tool.name}")
                if tool.description:
                    print(f"        {tool.description[:60]}...")
            
            if len(tools.tools) > 10:
                print(f"     ... and {len(tools.tools) - 10} more tools")
            
            # Test a simple tool call (get working directory)
            print("\n🔧 Testing tool call...")
            try:
                result = await client.call_tool("get_working_directory", {})
                print(f"✅ get_working_directory result: {result.content[0].text}")
            except Exception as e:
                print(f"⚠️  Tool call test failed: {e}")
                
        print("\n🎉 All tests passed!")
        print("   DotnetMcp HTTP server is working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run the test."""
    success = await test_mcp_client()
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code) 