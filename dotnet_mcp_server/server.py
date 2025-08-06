"""Dotnet MCP Server implementation."""

from typing import Dict, List, Optional, Any, Union
import json
import os
from pathlib import Path

from fastmcp import FastMCP, Context
from pydantic import BaseModel, Field

from .dotnet_client import DotnetClient
from .types import (
    DotnetCommandResult,
    DotnetBuildOptions,
    DotnetCleanOptions,
    DotnetRestoreOptions,
    DotnetRunOptions,
    DotnetTestOptions,
    DotnetPublishOptions,
    DotnetProcessInfo,
    VerbosityLevel,
    ConfigurationType,
)


class DotnetMcpServer:
    """Dotnet MCP Server for .NET development operations."""

    def __init__(
        self,
        name: str = "Dotnet MCP Server",
        dotnet_exe_path: Optional[str] = None,
        default_working_directory: Optional[str] = None,
    ) -> None:
        """Initialize Dotnet MCP Server.
        
        Args:
            name: Server name.
            dotnet_exe_path: Path to dotnet executable.
            default_working_directory: Default working directory.
        """
        self.mcp = FastMCP(name)
        self.dotnet_client = DotnetClient(dotnet_exe_path, default_working_directory)
        self._register_tools()
        self._register_resources()

    def _register_tools(self) -> None:
        """Register Dotnet tools with the MCP server."""

        @self.mcp.tool
        async def dotnet_build(
            ctx: Context,
            project_path: Optional[str] = None,
            configuration: ConfigurationType = "Debug",
            verbosity: Optional[VerbosityLevel] = None,
            framework: Optional[str] = None,
            runtime: Optional[str] = None,
            output: Optional[str] = None,
            no_restore: bool = False,
            force: bool = False,
            no_dependencies: bool = False,
            version_suffix: Optional[str] = None,
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Build a .NET project or solution with automatic process handling.
            
            This tool will automatically detect and kill conflicting dotnet processes
            if the build fails due to file locks, then retry the build.
            
            Args:
                project_path: Path to project or solution file (optional)
                configuration: Build configuration (Debug/Release)
                verbosity: Verbosity level (quiet/minimal/normal/detailed/diagnostic)
                framework: Target framework
                runtime: Target runtime identifier
                output: Output directory
                no_restore: Don't restore packages before building
                force: Force resolve all dependencies
                no_dependencies: Don't build project dependencies
                version_suffix: Version suffix
                additional_args: Additional arguments to pass to dotnet build
                working_directory: Working directory for build (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing build result
            """
            await ctx.info(f"Building .NET project: {project_path or 'current directory'}")
            
            # Create a temporary client with the specified working directory if provided
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetBuildOptions(
                project_path=project_path,
                configuration=configuration,
                verbosity=verbosity,
                framework=framework,
                runtime=runtime,
                output=output,
                no_restore=no_restore,
                force=force,
                no_dependencies=no_dependencies,
                version_suffix=version_suffix,
                additional_args=additional_args,
            )
            
            result = await client.build(options, working_directory)
            
            if result.success:
                await ctx.info(f"Build completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Build failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_clean(
            ctx: Context,
            project_path: Optional[str] = None,
            configuration: Optional[ConfigurationType] = None,
            framework: Optional[str] = None,
            runtime: Optional[str] = None,
            output: Optional[str] = None,
            verbosity: Optional[VerbosityLevel] = None,
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Clean build outputs of a .NET project or solution.
            
            Args:
                project_path: Path to project or solution file (optional)
                configuration: Build configuration to clean
                framework: Target framework
                runtime: Target runtime identifier
                output: Output directory to clean
                verbosity: Verbosity level
                additional_args: Additional arguments to pass to dotnet clean
                working_directory: Working directory for clean (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing clean result
            """
            await ctx.info(f"Cleaning .NET project: {project_path or 'current directory'}")
            
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetCleanOptions(
                project_path=project_path,
                configuration=configuration,
                framework=framework,
                runtime=runtime,
                output=output,
                verbosity=verbosity,
                additional_args=additional_args,
            )
            
            result = await client.clean(options, working_directory)
            
            if result.success:
                await ctx.info(f"Clean completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Clean failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_restore(
            ctx: Context,
            project_path: Optional[str] = None,
            packages_directory: Optional[str] = None,
            source: List[str] = [],
            runtime: Optional[str] = None,
            verbosity: Optional[VerbosityLevel] = None,
            force: bool = False,
            no_cache: bool = False,
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Restore dependencies for a .NET project.
            
            Args:
                project_path: Path to project or solution file (optional)
                packages_directory: NuGet packages directory
                source: NuGet package sources
                runtime: Target runtime identifier
                verbosity: Verbosity level
                force: Force resolve all dependencies
                no_cache: Don't use package cache
                additional_args: Additional arguments to pass to dotnet restore
                working_directory: Working directory for restore (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing restore result
            """
            await ctx.info(f"Restoring .NET project: {project_path or 'current directory'}")
            
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetRestoreOptions(
                project_path=project_path,
                packages_directory=packages_directory,
                source=source,
                runtime=runtime,
                verbosity=verbosity,
                force=force,
                no_cache=no_cache,
                additional_args=additional_args,
            )
            
            result = await client.restore(options, working_directory)
            
            if result.success:
                await ctx.info(f"Restore completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Restore failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_run(
            ctx: Context,
            project_path: Optional[str] = None,
            configuration: ConfigurationType = "Debug",
            framework: Optional[str] = None,
            runtime: Optional[str] = None,
            no_build: bool = False,
            no_restore: bool = False,
            verbosity: Optional[VerbosityLevel] = None,
            arguments: List[str] = [],
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Run a .NET project.
            
            Args:
                project_path: Path to project file (optional)
                configuration: Build configuration
                framework: Target framework
                runtime: Target runtime identifier
                no_build: Don't build before running
                no_restore: Don't restore before running
                verbosity: Verbosity level
                arguments: Arguments to pass to the application
                additional_args: Additional arguments to pass to dotnet run
                working_directory: Working directory for run (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing run result
            """
            await ctx.info(f"Running .NET project: {project_path or 'current directory'}")
            
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetRunOptions(
                project_path=project_path,
                configuration=configuration,
                framework=framework,
                runtime=runtime,
                no_build=no_build,
                no_restore=no_restore,
                verbosity=verbosity,
                arguments=arguments,
                additional_args=additional_args,
            )
            
            result = await client.run(options, working_directory)
            
            if result.success:
                await ctx.info(f"Run completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Run failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_test(
            ctx: Context,
            project_path: Optional[str] = None,
            configuration: ConfigurationType = "Debug",
            framework: Optional[str] = None,
            runtime: Optional[str] = None,
            no_build: bool = False,
            no_restore: bool = False,
            verbosity: Optional[VerbosityLevel] = None,
            logger: Optional[str] = None,
            results_directory: Optional[str] = None,
            filter: Optional[str] = None,
            collect: Optional[str] = None,
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Run tests for a .NET project.
            
            Args:
                project_path: Path to project or solution file (optional)
                configuration: Build configuration
                framework: Target framework
                runtime: Target runtime identifier
                no_build: Don't build before testing
                no_restore: Don't restore before testing
                verbosity: Verbosity level
                logger: Test logger
                results_directory: Test results directory
                filter: Test filter expression
                collect: Data collector
                additional_args: Additional arguments to pass to dotnet test
                working_directory: Working directory for test (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing test result
            """
            await ctx.info(f"Testing .NET project: {project_path or 'current directory'}")
            
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetTestOptions(
                project_path=project_path,
                configuration=configuration,
                framework=framework,
                runtime=runtime,
                no_build=no_build,
                no_restore=no_restore,
                verbosity=verbosity,
                logger=logger,
                results_directory=results_directory,
                filter=filter,
                collect=collect,
                additional_args=additional_args,
            )
            
            result = await client.test(options, working_directory)
            
            if result.success:
                await ctx.info(f"Test completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Test failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_publish(
            ctx: Context,
            project_path: Optional[str] = None,
            configuration: ConfigurationType = "Release",
            framework: Optional[str] = None,
            runtime: Optional[str] = None,
            output: Optional[str] = None,
            self_contained: Optional[bool] = None,
            no_build: bool = False,
            no_restore: bool = False,
            verbosity: Optional[VerbosityLevel] = None,
            version_suffix: Optional[str] = None,
            additional_args: List[str] = [],
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Publish a .NET project for deployment.
            
            Args:
                project_path: Path to project file (optional)
                configuration: Build configuration
                framework: Target framework
                runtime: Target runtime identifier
                output: Output directory
                self_contained: Publish as self-contained
                no_build: Don't build before publishing
                no_restore: Don't restore before publishing
                verbosity: Verbosity level
                version_suffix: Version suffix
                additional_args: Additional arguments to pass to dotnet publish
                working_directory: Working directory for publish (if not provided, uses server default)
                ctx: MCP context
                
            Returns:
                Dictionary containing publish result
            """
            await ctx.info(f"Publishing .NET project: {project_path or 'current directory'}")
            
            client = self.dotnet_client
            if working_directory:
                client = DotnetClient(self.dotnet_client.dotnet_exe_path, working_directory)
            
            options = DotnetPublishOptions(
                project_path=project_path,
                configuration=configuration,
                framework=framework,
                runtime=runtime,
                output=output,
                self_contained=self_contained,
                no_build=no_build,
                no_restore=no_restore,
                verbosity=verbosity,
                version_suffix=version_suffix,
                additional_args=additional_args,
            )
            
            result = await client.publish(options, working_directory)
            
            if result.success:
                await ctx.info(f"Publish completed successfully in {result.execution_time:.2f}s")
            else:
                await ctx.error(f"Publish failed: {result.error}")
            
            return {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "return_code": result.return_code,
                "command": result.command,
                "working_directory": result.working_directory,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_get_processes(
            ctx: Context,
        ) -> Dict[str, Any]:
            """Get list of currently running dotnet processes.
            
            Args:
                ctx: MCP context
                
            Returns:
                Dictionary containing process information
            """
            await ctx.info("Getting dotnet processes...")
            
            try:
                processes = await self.dotnet_client.get_dotnet_processes()
                
                process_list = []
                for proc in processes:
                    process_list.append({
                        "pid": proc.pid,
                        "name": proc.name,
                        "command_line": proc.command_line,
                        "working_directory": proc.working_directory,
                        "cpu_percent": proc.cpu_percent,
                        "memory_mb": proc.memory_mb,
                        "create_time": proc.create_time,
                    })
                
                await ctx.info(f"Found {len(process_list)} dotnet processes")
                
                return {
                    "success": True,
                    "process_count": len(process_list),
                    "processes": process_list,
                }
                
            except Exception as e:
                await ctx.error(f"Failed to get dotnet processes: {str(e)}")
                return {
                    "success": False,
                    "error": str(e),
                    "processes": [],
                }

        @self.mcp.tool
        async def dotnet_kill_processes(
            ctx: Context,
            working_directory: Optional[str] = None,
        ) -> Dict[str, Any]:
            """Kill dotnet processes, optionally filtered by working directory.
            
            Args:
                working_directory: If specified, only kill processes in this directory
                ctx: MCP context
                
            Returns:
                Dictionary containing killed process information
            """
            if working_directory:
                await ctx.info(f"Killing dotnet processes in: {working_directory}")
            else:
                await ctx.info("Killing all dotnet processes...")
            
            try:
                killed_pids = await self.dotnet_client.kill_dotnet_processes(working_directory)
                
                if killed_pids:
                    await ctx.info(f"Successfully killed {len(killed_pids)} processes: {killed_pids}")
                else:
                    await ctx.info("No dotnet processes found to kill")
                
                return {
                    "success": True,
                    "killed_count": len(killed_pids),
                    "killed_pids": killed_pids,
                }
                
            except Exception as e:
                await ctx.error(f"Failed to kill dotnet processes: {str(e)}")
                return {
                    "success": False,
                    "error": str(e),
                    "killed_pids": [],
                }

        @self.mcp.tool
        async def dotnet_version(
            ctx: Context,
        ) -> Dict[str, Any]:
            """Get dotnet version information.
            
            Args:
                ctx: MCP context
                
            Returns:
                Dictionary containing version information
            """
            await ctx.info("Getting dotnet version...")
            
            result = await self.dotnet_client.get_version()
            
            if result.success:
                await ctx.info(f"Dotnet version: {result.output}")
            else:
                await ctx.error(f"Failed to get version: {result.error}")
            
            return {
                "success": result.success,
                "version": result.output,
                "error": result.error,
                "command": result.command,
                "execution_time": result.execution_time,
            }

        @self.mcp.tool
        async def dotnet_info(
            ctx: Context,
        ) -> Dict[str, Any]:
            """Get dotnet environment information.
            
            Args:
                ctx: MCP context
                
            Returns:
                Dictionary containing environment information
            """
            await ctx.info("Getting dotnet environment info...")
            
            result = await self.dotnet_client.get_info()
            
            if result.success:
                await ctx.info("Successfully retrieved dotnet environment info")
            else:
                await ctx.error(f"Failed to get info: {result.error}")
            
            return {
                "success": result.success,
                "info": result.output,
                "error": result.error,
                "command": result.command,
                "execution_time": result.execution_time,
            }

    def _register_resources(self) -> None:
        """Register Dotnet resources with the MCP server."""

        @self.mcp.resource("dotnet://projects")
        async def list_projects(ctx: Context) -> str:
            """List .NET projects in the current directory."""
            await ctx.info("Scanning for .NET projects...")
            
            try:
                current_dir = Path(self.dotnet_client.default_working_directory)
                project_files = []
                
                # Find .csproj, .vbproj, .fsproj files
                for pattern in ["**/*.csproj", "**/*.vbproj", "**/*.fsproj", "**/*.sln"]:
                    project_files.extend(current_dir.glob(pattern))
                
                projects_info = []
                for project_file in project_files:
                    rel_path = project_file.relative_to(current_dir)
                    projects_info.append({
                        "name": project_file.stem,
                        "path": str(rel_path),
                        "type": project_file.suffix,
                        "absolute_path": str(project_file),
                    })
                
                return json.dumps({
                    "projects": projects_info,
                    "total_count": len(projects_info),
                    "scan_directory": str(current_dir),
                }, indent=2)
                
            except Exception as e:
                return json.dumps({
                    "error": f"Failed to scan for projects: {str(e)}",
                    "projects": [],
                    "total_count": 0,
                })

    def run(
        self,
        transport: str = "stdio",
        host: str = "127.0.0.1",
        port: int = 8000,
    ) -> None:
        """Run the MCP server.
        
        Args:
            transport: Transport protocol ("stdio", "http", or "sse")
            host: Host address for http/sse transport
            port: Port number for http/sse transport
        """
        if transport == "stdio":
            self.mcp.run(transport="stdio")
        elif transport == "http":
            self.mcp.run(transport="http", host=host, port=port)
        elif transport == "sse":
            self.mcp.run(transport="sse", host=host, port=port)
        else:
            raise ValueError(f"Unsupported transport: {transport}") 