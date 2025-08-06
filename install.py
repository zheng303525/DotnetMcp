"""Installation and setup script for Dotnet MCP Server."""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True


def check_dotnet():
    """Check if dotnet is available."""
    try:
        result = subprocess.run(
            ["dotnet", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"✅ .NET SDK version: {version}")
            return True
        else:
            print("❌ dotnet command failed")
            return False
            
    except FileNotFoundError:
        print("❌ dotnet command not found")
        print("Please install .NET SDK from https://dotnet.microsoft.com/download")
        return False
    except subprocess.TimeoutExpired:
        print("❌ dotnet command timed out")
        return False
    except Exception as e:
        print(f"❌ Error checking dotnet: {e}")
        return False


def install_package():
    """Install the package in development mode."""
    try:
        print("📦 Installing Dotnet MCP Server...")
        
        # Install the package
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", "."],
            cwd=Path(__file__).parent,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Package installed successfully")
            return True
        else:
            print("❌ Package installation failed")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error installing package: {e}")
        return False


def install_dev_dependencies():
    """Install development dependencies."""
    try:
        print("🔧 Installing development dependencies...")
        
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-e", ".[dev]"],
            cwd=Path(__file__).parent,
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ Development dependencies installed")
            return True
        else:
            print("❌ Development dependencies installation failed")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error installing dev dependencies: {e}")
        return False


def test_server():
    """Test if the server can be imported and basic functionality works."""
    try:
        print("🧪 Testing server functionality...")
        
        # Test import
        from dotnet_mcp_server import DotnetMcpServer
        from dotnet_mcp_server.types import DotnetBuildOptions
        
        # Test server creation
        server = DotnetMcpServer(name="Test Server")
        
        print("✅ Server import and creation successful")
        return True
        
    except Exception as e:
        print(f"❌ Server test failed: {e}")
        return False


def test_command_line():
    """Test the command line interface."""
    try:
        print("🔧 Testing command line interface...")
        
        result = subprocess.run(
            [sys.executable, "-m", "dotnet_mcp_server.main", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ Command line interface working")
            return True
        else:
            print("❌ Command line interface test failed")
            print(f"Error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Command line test timed out")
        return False
    except Exception as e:
        print(f"❌ Error testing CLI: {e}")
        return False


def main():
    """Main installation process."""
    print("🚀 Dotnet MCP Server Installation")
    print("=" * 40)
    
    # Check prerequisites
    print("\n📋 Checking prerequisites...")
    
    if not check_python_version():
        sys.exit(1)
    
    if not check_dotnet():
        print("⚠️  Warning: .NET SDK not found. Some functionality may not work.")
        response = input("Continue installation anyway? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            sys.exit(1)
    
    # Install package
    print("\n📦 Installing package...")
    if not install_package():
        sys.exit(1)
    
    # Ask for dev dependencies
    print("\n🔧 Development dependencies...")
    dev_response = input("Install development dependencies? (y/N): ")
    if dev_response.lower() in ['y', 'yes']:
        if not install_dev_dependencies():
            print("⚠️  Development dependencies installation failed, but continuing...")
    
    # Test installation
    print("\n🧪 Testing installation...")
    if not test_server():
        print("⚠️  Server test failed, but installation may still work")
    
    if not test_command_line():
        print("⚠️  CLI test failed, but installation may still work")
    
    # Show usage information
    print("\n✅ Installation completed!")
    print("\n🎯 Usage:")
    print("  # Start the server (stdio transport)")
    print("  dotnet-mcp-server")
    print()
    print("  # Start with HTTP transport")
    print("  dotnet-mcp-server --transport http --port 8080")
    print()
    print("  # Start with custom working directory")
    print("  dotnet-mcp-server --working-directory /path/to/project")
    print()
    print("  # Run example")
    print("  python example.py")
    print()
    print("📚 For more information, see README.md")


if __name__ == "__main__":
    main() 