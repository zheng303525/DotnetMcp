"""Example usage of Dotnet MCP Server."""

import asyncio
from dotnet_mcp_server import DotnetMcpServer
from dotnet_mcp_server.types import DotnetBuildOptions


async def example_usage():
    """Example of using DotnetMcpServer programmatically."""
    
    # Create server instance
    server = DotnetMcpServer(
        name="Example Dotnet Server",
        default_working_directory="./sample-project"
    )
    
    print("Dotnet MCP Server created successfully!")
    print(f"Default working directory: {server.dotnet_client.default_working_directory}")
    
    # Example of checking dotnet version
    try:
        version_result = await server.dotnet_client.get_version()
        if version_result.success:
            print(f"Dotnet version: {version_result.output}")
        else:
            print(f"Failed to get version: {version_result.error}")
    except Exception as e:
        print(f"Error checking dotnet version: {e}")
    
    # Example of building a project
    try:
        build_options = DotnetBuildOptions(
            configuration="Debug",
            verbosity="normal"
        )
        
        print("Starting build...")
        build_result = await server.dotnet_client.build(build_options)
        
        if build_result.success:
            print(f"Build completed successfully in {build_result.execution_time:.2f}s")
            print(f"Output: {build_result.output[:200]}...")  # First 200 chars
        else:
            print(f"Build failed: {build_result.error}")
            
    except Exception as e:
        print(f"Error during build: {e}")
    
    # Example of getting running processes
    try:
        processes = await server.dotnet_client.get_dotnet_processes()
        print(f"\nFound {len(processes)} dotnet processes:")
        for proc in processes[:5]:  # Show first 5
            print(f"  PID {proc.pid}: {proc.name} - {proc.memory_mb:.1f}MB")
    except Exception as e:
        print(f"Error getting processes: {e}")


def main():
    """Main function to run the example."""
    print("Dotnet MCP Server Example")
    print("=" * 40)
    
    try:
        asyncio.run(example_usage())
    except KeyboardInterrupt:
        print("\nExample interrupted by user.")
    except Exception as e:
        print(f"Example failed: {e}")


if __name__ == "__main__":
    main() 