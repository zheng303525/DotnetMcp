"""Dotnet client for executing dotnet commands."""

import asyncio
import os
import time
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
import psutil

from .types import (
    DotnetCommandResult,
    DotnetBuildOptions,
    DotnetCleanOptions,
    DotnetRestoreOptions,
    DotnetRunOptions,
    DotnetTestOptions,
    DotnetPublishOptions,
    DotnetProcessInfo,
    DotnetProjectInfo,
)


class DotnetClient:
    """Client for executing dotnet commands and managing processes."""

    def __init__(
        self,
        dotnet_exe_path: Optional[str] = None,
        default_working_directory: Optional[str] = None,
    ) -> None:
        """Initialize Dotnet client.
        
        Args:
            dotnet_exe_path: Path to dotnet executable. If None, uses 'dotnet' from PATH.
            default_working_directory: Default working directory for commands.
        """
        self.dotnet_exe_path = dotnet_exe_path or "dotnet"
        self.default_working_directory = default_working_directory or os.getcwd()
        
        # Verify dotnet is available
        if not self._is_dotnet_available():
            raise RuntimeError(f"Dotnet executable not found: {self.dotnet_exe_path}")

    def _is_dotnet_available(self) -> bool:
        """Check if dotnet executable is available."""
        try:
            if self.dotnet_exe_path == "dotnet":
                return shutil.which("dotnet") is not None
            else:
                return Path(self.dotnet_exe_path).exists()
        except Exception:
            return False

    async def _execute_command(
        self,
        command: List[str],
        working_directory: Optional[str] = None,
        timeout: Optional[float] = None,
    ) -> DotnetCommandResult:
        """Execute a dotnet command.
        
        Args:
            command: Command arguments list
            working_directory: Working directory for command execution
            timeout: Command timeout in seconds
            
        Returns:
            Command execution result
        """
        work_dir = working_directory or self.default_working_directory
        full_command = [self.dotnet_exe_path] + command
        command_str = " ".join(full_command)
        
        start_time = time.time()
        
        try:
            process = await asyncio.create_subprocess_exec(
                *full_command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=work_dir,
            )
            
            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=timeout
            )
            
            execution_time = time.time() - start_time
            return_code = process.returncode or 0
            
            return DotnetCommandResult(
                success=return_code == 0,
                output=stdout.decode("utf-8", errors="replace").strip(),
                error=stderr.decode("utf-8", errors="replace").strip(),
                return_code=return_code,
                command=command_str,
                working_directory=work_dir,
                execution_time=execution_time,
            )
            
        except asyncio.TimeoutError:
            execution_time = time.time() - start_time
            return DotnetCommandResult(
                success=False,
                output="",
                error=f"Command timed out after {timeout} seconds",
                return_code=-1,
                command=command_str,
                working_directory=work_dir,
                execution_time=execution_time,
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return DotnetCommandResult(
                success=False,
                output="",
                error=f"Failed to execute command: {str(e)}",
                return_code=-1,
                command=command_str,
                working_directory=work_dir,
                execution_time=execution_time,
            )

    async def get_dotnet_processes(self) -> List[DotnetProcessInfo]:
        """Get list of running dotnet processes."""
        processes = []
        
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd', 'cpu_percent', 'memory_info', 'create_time']):
                try:
                    proc_info = proc.info
                    if (proc_info['name'] and 
                        ('dotnet' in proc_info['name'].lower() or 
                         (proc_info['cmdline'] and any('dotnet' in arg.lower() for arg in proc_info['cmdline'])))):
                        
                        memory_mb = proc_info['memory_info'].rss / 1024 / 1024 if proc_info['memory_info'] else 0
                        
                        process_info = DotnetProcessInfo(
                            pid=proc_info['pid'],
                            name=proc_info['name'] or '',
                            command_line=' '.join(proc_info['cmdline']) if proc_info['cmdline'] else '',
                            working_directory=proc_info['cwd'] or '',
                            cpu_percent=proc_info['cpu_percent'] or 0.0,
                            memory_mb=memory_mb,
                            create_time=proc_info['create_time'] or 0.0,
                        )
                        processes.append(process_info)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
                    
        except Exception:
            pass
            
        return processes

    async def kill_dotnet_processes(self, working_directory: Optional[str] = None) -> List[int]:
        """Kill dotnet processes, optionally filtered by working directory.
        
        Args:
            working_directory: If specified, only kill processes in this directory
            
        Returns:
            List of killed process PIDs
        """
        killed_pids = []
        processes = await self.get_dotnet_processes()
        
        for proc_info in processes:
            try:
                # Filter by working directory if specified
                if working_directory:
                    if not proc_info.working_directory or not Path(proc_info.working_directory).is_relative_to(Path(working_directory)):
                        continue
                
                proc = psutil.Process(proc_info.pid)
                proc.terminate()
                
                # Wait for graceful termination
                try:
                    proc.wait(timeout=5)
                except psutil.TimeoutExpired:
                    # Force kill if needed
                    proc.kill()
                    proc.wait(timeout=3)
                
                killed_pids.append(proc_info.pid)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            except Exception:
                continue
                
        return killed_pids

    async def build(self, options: DotnetBuildOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet build command with automatic process handling.
        
        Args:
            options: Build options
            working_directory: Working directory for build
            
        Returns:
            Build command result
        """
        work_dir = working_directory or self.default_working_directory
        
        # Try build first
        result = await self._build_internal(options, work_dir)
        
        # If build failed due to process issues, kill processes and retry
        if not result.success and self._is_process_lock_error(result.error):
            killed_pids = await self.kill_dotnet_processes(work_dir)
            if killed_pids:
                # Wait a moment for cleanup
                await asyncio.sleep(1)
                # Retry build
                result = await self._build_internal(options, work_dir)
                if result.success:
                    result.output += f"\n[INFO] Killed {len(killed_pids)} processes and retried successfully"
                else:
                    result.error += f"\n[INFO] Killed {len(killed_pids)} processes but build still failed"
        
        return result

    async def _build_internal(self, options: DotnetBuildOptions, working_directory: str) -> DotnetCommandResult:
        """Internal build method."""
        command = ["build"]
        
        if options.project_path:
            command.append(options.project_path)
        
        if options.configuration:
            command.extend(["--configuration", options.configuration])
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        if options.framework:
            command.extend(["--framework", options.framework])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.output:
            command.extend(["--output", options.output])
        
        if options.no_restore:
            command.append("--no-restore")
        
        if options.force:
            command.append("--force")
        
        if options.no_dependencies:
            command.append("--no-dependencies")
        
        if options.version_suffix:
            command.extend(["--version-suffix", options.version_suffix])
        
        command.extend(options.additional_args)
        
        return await self._execute_command(command, working_directory)

    def _is_process_lock_error(self, error_message: str) -> bool:
        """Check if error indicates process lock issues."""
        lock_indicators = [
            "because it is being used by another process",
            "cannot access the file",
            "process cannot access the file", 
            "file is in use",
            "being used by another process",
            "MSB3024",  # MSBuild error for file in use
            "MSB4057",  # MSBuild error for missing target
        ]
        error_lower = error_message.lower()
        return any(indicator.lower() in error_lower for indicator in lock_indicators)

    async def clean(self, options: DotnetCleanOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet clean command."""
        command = ["clean"]
        
        if options.project_path:
            command.append(options.project_path)
        
        if options.configuration:
            command.extend(["--configuration", options.configuration])
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        if options.framework:
            command.extend(["--framework", options.framework])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.output:
            command.extend(["--output", options.output])
        
        command.extend(options.additional_args)
        
        return await self._execute_command(command, working_directory)

    async def restore(self, options: DotnetRestoreOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet restore command."""
        command = ["restore"]
        
        if options.project_path:
            command.append(options.project_path)
        
        if options.packages_directory:
            command.extend(["--packages", options.packages_directory])
        
        for source in options.source:
            command.extend(["--source", source])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        if options.force:
            command.append("--force")
        
        if options.no_cache:
            command.append("--no-cache")
        
        command.extend(options.additional_args)
        
        return await self._execute_command(command, working_directory)

    async def run(self, options: DotnetRunOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet run command."""
        command = ["run"]
        
        if options.project_path:
            command.extend(["--project", options.project_path])
        
        if options.configuration:
            command.extend(["--configuration", options.configuration])
        
        if options.framework:
            command.extend(["--framework", options.framework])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.no_build:
            command.append("--no-build")
        
        if options.no_restore:
            command.append("--no-restore")
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        command.extend(options.additional_args)
        
        if options.arguments:
            command.append("--")
            command.extend(options.arguments)
        
        return await self._execute_command(command, working_directory)

    async def test(self, options: DotnetTestOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet test command."""
        command = ["test"]
        
        if options.project_path:
            command.append(options.project_path)
        
        if options.configuration:
            command.extend(["--configuration", options.configuration])
        
        if options.framework:
            command.extend(["--framework", options.framework])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.no_build:
            command.append("--no-build")
        
        if options.no_restore:
            command.append("--no-restore")
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        if options.logger:
            command.extend(["--logger", options.logger])
        
        if options.results_directory:
            command.extend(["--results-directory", options.results_directory])
        
        if options.filter:
            command.extend(["--filter", options.filter])
        
        if options.collect:
            command.extend(["--collect", options.collect])
        
        command.extend(options.additional_args)
        
        return await self._execute_command(command, working_directory)

    async def publish(self, options: DotnetPublishOptions, working_directory: Optional[str] = None) -> DotnetCommandResult:
        """Execute dotnet publish command."""
        command = ["publish"]
        
        if options.project_path:
            command.append(options.project_path)
        
        if options.configuration:
            command.extend(["--configuration", options.configuration])
        
        if options.framework:
            command.extend(["--framework", options.framework])
        
        if options.runtime:
            command.extend(["--runtime", options.runtime])
        
        if options.output:
            command.extend(["--output", options.output])
        
        if options.self_contained is not None:
            command.append("--self-contained" if options.self_contained else "--no-self-contained")
        
        if options.no_build:
            command.append("--no-build")
        
        if options.no_restore:
            command.append("--no-restore")
        
        if options.verbosity:
            command.extend(["--verbosity", options.verbosity])
        
        if options.version_suffix:
            command.extend(["--version-suffix", options.version_suffix])
        
        command.extend(options.additional_args)
        
        return await self._execute_command(command, working_directory)

    async def get_version(self) -> DotnetCommandResult:
        """Get dotnet version information."""
        return await self._execute_command(["--version"])

    async def get_info(self) -> DotnetCommandResult:
        """Get dotnet environment information."""
        return await self._execute_command(["--info"]) 