"""Tests for DotnetClient."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path

from dotnet_mcp_server.dotnet_client import DotnetClient
from dotnet_mcp_server.types import DotnetBuildOptions, DotnetCommandResult


class TestDotnetClient:
    """Test cases for DotnetClient."""

    @patch("shutil.which")
    def test_init_with_default_dotnet_path(self, mock_which):
        """Test initialization with default dotnet path."""
        mock_which.return_value = "/usr/bin/dotnet"
        
        client = DotnetClient()
        
        assert client.dotnet_exe_path == "dotnet"
        assert client.default_working_directory == Path.cwd()

    @patch("pathlib.Path.exists")
    def test_init_with_custom_dotnet_path(self, mock_exists):
        """Test initialization with custom dotnet path."""
        mock_exists.return_value = True
        custom_path = "/custom/dotnet"
        
        client = DotnetClient(dotnet_exe_path=custom_path)
        
        assert client.dotnet_exe_path == custom_path

    @patch("shutil.which")
    def test_init_dotnet_not_found(self, mock_which):
        """Test initialization when dotnet is not found."""
        mock_which.return_value = None
        
        with pytest.raises(RuntimeError, match="Dotnet executable not found"):
            DotnetClient()

    @pytest.mark.asyncio
    @patch("asyncio.create_subprocess_exec")
    async def test_execute_command_success(self, mock_subprocess):
        """Test successful command execution."""
        # Mock process
        mock_process = AsyncMock()
        mock_process.returncode = 0
        mock_process.communicate.return_value = (b"Build succeeded.", b"")
        mock_subprocess.return_value = mock_process
        
        with patch("shutil.which", return_value="/usr/bin/dotnet"):
            client = DotnetClient()
            result = await client._execute_command(["build"])
        
        assert result.success is True
        assert result.output == "Build succeeded."
        assert result.error == ""
        assert result.return_code == 0

    @pytest.mark.asyncio
    @patch("asyncio.create_subprocess_exec")
    async def test_execute_command_failure(self, mock_subprocess):
        """Test failed command execution."""
        # Mock process
        mock_process = AsyncMock()
        mock_process.returncode = 1
        mock_process.communicate.return_value = (b"", b"Build failed.")
        mock_subprocess.return_value = mock_process
        
        with patch("shutil.which", return_value="/usr/bin/dotnet"):
            client = DotnetClient()
            result = await client._execute_command(["build"])
        
        assert result.success is False
        assert result.output == ""
        assert result.error == "Build failed."
        assert result.return_code == 1

    def test_is_process_lock_error(self):
        """Test process lock error detection."""
        with patch("shutil.which", return_value="/usr/bin/dotnet"):
            client = DotnetClient()
        
        # Test various lock error messages
        assert client._is_process_lock_error("file is being used by another process")
        assert client._is_process_lock_error("MSB3024: Could not copy")
        assert client._is_process_lock_error("cannot access the file")
        assert client._is_process_lock_error("file is in use")
        
        # Test non-lock errors
        assert not client._is_process_lock_error("Compilation error")
        assert not client._is_process_lock_error("Missing reference")

    @pytest.mark.asyncio
    @patch("psutil.process_iter")
    async def test_get_dotnet_processes(self, mock_process_iter):
        """Test getting dotnet processes."""
        # Mock process
        mock_proc = MagicMock()
        mock_proc.info = {
            'pid': 1234,
            'name': 'dotnet',
            'cmdline': ['dotnet', 'build'],
            'cwd': '/path/to/project',
            'cpu_percent': 10.5,
            'memory_info': MagicMock(rss=1024*1024*100),  # 100MB
            'create_time': 1234567890.0
        }
        mock_process_iter.return_value = [mock_proc]
        
        with patch("shutil.which", return_value="/usr/bin/dotnet"):
            client = DotnetClient()
            processes = await client.get_dotnet_processes()
        
        assert len(processes) == 1
        assert processes[0].pid == 1234
        assert processes[0].name == 'dotnet'
        assert processes[0].memory_mb == 100.0

    @pytest.mark.asyncio
    async def test_build_with_options(self):
        """Test build with various options."""
        with patch("shutil.which", return_value="/usr/bin/dotnet"):
            client = DotnetClient()
        
        # Mock _build_internal method
        expected_result = DotnetCommandResult(
            success=True,
            output="Build succeeded",
            error="",
            return_code=0,
            command="dotnet build",
            working_directory="/test",
            execution_time=1.0
        )
        
        with patch.object(client, '_build_internal', return_value=expected_result):
            options = DotnetBuildOptions(
                configuration="Release",
                verbosity="normal"
            )
            result = await client.build(options)
        
        assert result.success is True
        assert result.output == "Build succeeded" 