.PHONY: help install install-dev test test-cov lint format type-check clean build publish

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install the package
	pip install -e .

install-dev: ## Install development dependencies
	pip install -e ".[dev]"
	pre-commit install

test: ## Run tests
	pytest

test-cov: ## Run tests with coverage
	pytest --cov=dotnet_mcp_server --cov-report=html --cov-report=term-missing

lint: ## Run linting
	flake8 dotnet_mcp_server tests

format: ## Format code
	black dotnet_mcp_server tests
	isort dotnet_mcp_server tests

format-check: ## Check code formatting
	black --check dotnet_mcp_server tests
	isort --check-only dotnet_mcp_server tests

type-check: ## Run type checking
	mypy dotnet_mcp_server

quality: format lint type-check ## Run all quality checks

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

build: clean ## Build the package
	python -m build

publish: build ## Publish to PyPI
	python -m twine upload dist/*

dev-server: ## Run development server
	python -m dotnet_mcp_server.main

dev-server-http: ## Run development server with HTTP transport
	python -m dotnet_mcp_server.main --transport http --host 0.0.0.0 --port 8080

check-dotnet: ## Check if dotnet is available
	dotnet --version || echo "Dotnet not found in PATH" 