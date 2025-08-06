"""Type definitions for Dotnet MCP Server."""

from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field


class DotnetCommandResult(BaseModel):
    """Result of a dotnet command execution."""
    
    success: bool = Field(description="Whether the command executed successfully")
    output: str = Field(description="Standard output from the command") 
    error: str = Field(description="Standard error from the command")
    return_code: int = Field(description="Return code from the command")
    command: str = Field(description="The full command that was executed")
    working_directory: str = Field(description="Working directory where command was executed")
    execution_time: float = Field(description="Execution time in seconds")


class DotnetBuildOptions(BaseModel):
    """Options for dotnet build command."""
    
    project_path: Optional[str] = Field(None, description="Path to project or solution file")
    configuration: Optional[str] = Field("Debug", description="Build configuration (Debug/Release)")
    verbosity: Optional[str] = Field(None, description="Verbosity level (quiet/minimal/normal/detailed/diagnostic)")
    framework: Optional[str] = Field(None, description="Target framework")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    output: Optional[str] = Field(None, description="Output directory")
    no_restore: bool = Field(False, description="Don't restore packages before building")
    force: bool = Field(False, description="Force resolve all dependencies")
    no_dependencies: bool = Field(False, description="Don't build project dependencies") 
    version_suffix: Optional[str] = Field(None, description="Version suffix")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetCleanOptions(BaseModel):
    """Options for dotnet clean command."""
    
    project_path: Optional[str] = Field(None, description="Path to project or solution file")
    configuration: Optional[str] = Field(None, description="Build configuration to clean")
    framework: Optional[str] = Field(None, description="Target framework")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    output: Optional[str] = Field(None, description="Output directory to clean")
    verbosity: Optional[str] = Field(None, description="Verbosity level")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetRestoreOptions(BaseModel):
    """Options for dotnet restore command."""
    
    project_path: Optional[str] = Field(None, description="Path to project or solution file")
    packages_directory: Optional[str] = Field(None, description="NuGet packages directory")
    source: List[str] = Field(default_factory=list, description="NuGet package sources")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    verbosity: Optional[str] = Field(None, description="Verbosity level")
    force: bool = Field(False, description="Force resolve all dependencies")
    no_cache: bool = Field(False, description="Don't use package cache")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetRunOptions(BaseModel):
    """Options for dotnet run command."""
    
    project_path: Optional[str] = Field(None, description="Path to project file")
    configuration: Optional[str] = Field("Debug", description="Build configuration")
    framework: Optional[str] = Field(None, description="Target framework")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    no_build: bool = Field(False, description="Don't build before running")
    no_restore: bool = Field(False, description="Don't restore before running")
    verbosity: Optional[str] = Field(None, description="Verbosity level")
    arguments: List[str] = Field(default_factory=list, description="Arguments to pass to the application")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetTestOptions(BaseModel):
    """Options for dotnet test command."""
    
    project_path: Optional[str] = Field(None, description="Path to project or solution file")
    configuration: Optional[str] = Field("Debug", description="Build configuration")
    framework: Optional[str] = Field(None, description="Target framework")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    no_build: bool = Field(False, description="Don't build before testing")
    no_restore: bool = Field(False, description="Don't restore before testing")
    verbosity: Optional[str] = Field(None, description="Verbosity level")
    logger: Optional[str] = Field(None, description="Test logger")
    results_directory: Optional[str] = Field(None, description="Test results directory")
    filter: Optional[str] = Field(None, description="Test filter expression")
    collect: Optional[str] = Field(None, description="Data collector")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetPublishOptions(BaseModel):
    """Options for dotnet publish command."""
    
    project_path: Optional[str] = Field(None, description="Path to project file")
    configuration: Optional[str] = Field("Release", description="Build configuration")
    framework: Optional[str] = Field(None, description="Target framework")
    runtime: Optional[str] = Field(None, description="Target runtime identifier")
    output: Optional[str] = Field(None, description="Output directory")
    self_contained: Optional[bool] = Field(None, description="Publish as self-contained")
    no_build: bool = Field(False, description="Don't build before publishing")
    no_restore: bool = Field(False, description="Don't restore before publishing")
    verbosity: Optional[str] = Field(None, description="Verbosity level")
    version_suffix: Optional[str] = Field(None, description="Version suffix")
    additional_args: List[str] = Field(default_factory=list, description="Additional arguments")


class DotnetProcessInfo(BaseModel):
    """Information about a dotnet process."""
    
    pid: int = Field(description="Process ID")
    name: str = Field(description="Process name")
    command_line: str = Field(description="Full command line")
    working_directory: str = Field(description="Working directory")
    cpu_percent: float = Field(description="CPU usage percentage")
    memory_mb: float = Field(description="Memory usage in MB")
    create_time: float = Field(description="Process creation time")


class DotnetProjectInfo(BaseModel):
    """Information about a .NET project."""
    
    name: str = Field(description="Project name")
    path: str = Field(description="Project file path")
    framework: str = Field(description="Target framework")
    output_type: str = Field(description="Output type (Exe, Library, etc.)")
    dependencies: List[str] = Field(default_factory=list, description="Project dependencies")
    package_references: List[Dict[str, str]] = Field(default_factory=list, description="Package references")


VerbosityLevel = Literal["quiet", "minimal", "normal", "detailed", "diagnostic"]
ConfigurationType = Literal["Debug", "Release"] 