# Dotnet MCP Server

A FastMCP server for .NET development operations that provides comprehensive tools for building, testing, and managing .NET projects.

## Features

- **Build Management**: Execute `dotnet build` with automatic process conflict resolution
- **Project Operations**: Clean, restore, run, test, and publish .NET projects
- **Process Management**: Monitor and kill dotnet processes to resolve build conflicts
- **Project Discovery**: Automatically discover .NET projects in directory trees
- **Comprehensive Configuration**: Full support for all dotnet CLI options

## Key Capabilities

### Automatic Process Handling
The server automatically detects and resolves process conflicts during build operations:
- Identifies when build failures are caused by file locks
- Automatically kills conflicting dotnet processes
- Retries the build operation after cleanup
- Provides detailed feedback on process management actions

### Supported Commands
- `dotnet build` - Build projects with auto-retry on process conflicts
- `dotnet clean` - Clean build outputs
- `dotnet restore` - Restore NuGet packages
- `dotnet run` - Run applications
- `dotnet test` - Execute tests
- `dotnet publish` - Publish for deployment
- Process management tools for monitoring and cleanup

## Installation

### Prerequisites
- Python 3.10 or higher
- .NET SDK installed and available in PATH (or specify custom path)

### Install from Source
```bash
cd DotnetMcp
pip install -e .
```

### Install Development Dependencies
```bash
pip install -e ".[dev]"
```

## Usage

### As a Standalone Server
```bash
# Start with default settings (stdio transport)
dotnet-mcp-server

# Start with custom dotnet path
dotnet-mcp-server --dotnet-exe-path /custom/path/to/dotnet

# Start with custom working directory
dotnet-mcp-server --working-directory /path/to/project

# Start HTTP server
dotnet-mcp-server --transport http --host 0.0.0.0 --port 8080
```

### Command Line Options
```
--name                  Server name (default: "Dotnet MCP Server")
--dotnet-exe-path      Path to dotnet executable (default: "dotnet" from PATH)
--working-directory    Default working directory (default: current directory)
--transport            Transport protocol: stdio, http, sse (default: stdio)
--host                 Host for HTTP/SSE (default: 127.0.0.1)
--port                 Port for HTTP/SSE (default: 8000)
--version              Show version information
```

## Available Tools

### dotnet_build
Build .NET projects with automatic process conflict resolution.

**Parameters:**
- `project_path` (optional): Path to project or solution file
- `configuration`: Build configuration (Debug/Release)
- `verbosity`: Verbosity level (quiet/minimal/normal/detailed/diagnostic)
- `framework`: Target framework
- `runtime`: Target runtime identifier
- `output`: Output directory
- `no_restore`: Skip package restore
- `force`: Force dependency resolution
- `no_dependencies`: Skip building dependencies
- `version_suffix`: Version suffix
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### dotnet_clean
Clean build outputs.

**Parameters:**
- `project_path` (optional): Path to project or solution file
- `configuration`: Build configuration to clean
- `framework`: Target framework
- `runtime`: Target runtime identifier
- `output`: Output directory
- `verbosity`: Verbosity level
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### dotnet_restore
Restore NuGet packages.

**Parameters:**
- `project_path` (optional): Path to project or solution file
- `packages_directory`: NuGet packages directory
- `source`: List of NuGet package sources
- `runtime`: Target runtime identifier
- `verbosity`: Verbosity level
- `force`: Force dependency resolution
- `no_cache`: Skip package cache
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### dotnet_run
Run .NET applications.

**Parameters:**
- `project_path` (optional): Path to project file
- `configuration`: Build configuration
- `framework`: Target framework
- `runtime`: Target runtime identifier
- `no_build`: Skip building
- `no_restore`: Skip restoring
- `verbosity`: Verbosity level
- `arguments`: Application arguments
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### dotnet_test
Execute tests.

**Parameters:**
- `project_path` (optional): Path to project or solution file
- `configuration`: Build configuration
- `framework`: Target framework
- `runtime`: Target runtime identifier
- `no_build`: Skip building
- `no_restore`: Skip restoring
- `verbosity`: Verbosity level
- `logger`: Test logger
- `results_directory`: Test results directory
- `filter`: Test filter expression
- `collect`: Data collector
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### dotnet_publish
Publish applications for deployment.

**Parameters:**
- `project_path` (optional): Path to project file
- `configuration`: Build configuration (default: Release)
- `framework`: Target framework
- `runtime`: Target runtime identifier
- `output`: Output directory
- `self_contained`: Publish as self-contained
- `no_build`: Skip building
- `no_restore`: Skip restoring
- `verbosity`: Verbosity level
- `version_suffix`: Version suffix
- `additional_args`: Additional CLI arguments
- `working_directory`: Working directory override

### Process Management Tools

#### dotnet_get_processes
Get list of running dotnet processes with detailed information.

#### dotnet_kill_processes
Kill dotnet processes, optionally filtered by working directory.

**Parameters:**
- `working_directory` (optional): Only kill processes in this directory

### Information Tools

#### dotnet_version
Get dotnet version information.

#### dotnet_info
Get comprehensive dotnet environment information.

## Available Resources

### dotnet://projects
Lists all .NET projects (*.csproj, *.vbproj, *.fsproj, *.sln) in the current directory tree.

## Architecture

The server is built using the FastMCP framework and consists of several components:

- **DotnetClient**: Handles dotnet command execution and process management
- **DotnetMcpServer**: MCP server implementation with tool and resource registration
- **Type System**: Comprehensive type definitions using Pydantic models
- **Process Management**: Automatic detection and resolution of build conflicts

## Development

### Project Structure
```
DotnetMcp/
├── dotnet_mcp_server/
│   ├── __init__.py
│   ├── main.py          # Entry point
│   ├── server.py        # MCP server implementation
│   ├── dotnet_client.py # Dotnet command execution
│   ├── types.py         # Type definitions
│   └── py.typed         # Type marker
├── tests/               # Test suite
├── pyproject.toml       # Project configuration
├── requirements.txt     # Dependencies
├── requirements-dev.txt # Development dependencies
└── README.md           # This file
```

### Running Tests
```bash
pytest
```

### Code Quality
```bash
# Type checking
mypy dotnet_mcp_server

# Code formatting
black dotnet_mcp_server
isort dotnet_mcp_server

# Linting
flake8 dotnet_mcp_server
```

## Error Handling

The server provides comprehensive error handling:

- **Process Conflicts**: Automatic detection and resolution of build conflicts
- **Command Failures**: Detailed error reporting with command context
- **Timeout Management**: Configurable timeouts for long-running operations
- **Path Resolution**: Intelligent handling of relative and absolute paths

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License - see LICENSE file for details. 