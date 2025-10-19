# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Email alerting system for wind farm operational failures using Azure Communication Services. Python 3.13+ with Pydantic configuration and Rich logging.

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── email_config.py       # Pydantic settings & configuration
│   ├── email_sender.py       # Azure Communication Services wrapper
│   └── wind_farm_monitor.py  # Main monitoring script (cron job)
├── tests/
│   ├── __init__.py
│   └── test_email.py         # Email functionality tests
├── .env                      # Environment variables (not in git)
├── .env.example              # Example environment file
└── pyproject.toml            # Project configuration
```

## Quick Start

```bash
# Install dependencies
uv sync

# Configure environment
cp .env.example .env
# Edit .env with Azure credentials

# Test setup
python -m tests.test_email

# Run monitoring
python -m src.wind_farm_monitor
```

## Development

```bash
# Linting
ruff check .
ruff check --fix .

# Formatting
ruff format .

# Tests
pytest
```

## Architecture

**Three-layer design:**

1. **src/email_config.py** - Pydantic Settings for environment configuration
   - Loads from `.env` file with automatic validation
   - `load_email_config()` returns validated `EmailConfig` instance
   - Key properties: `sender_address`, `recipient_list`, `connection_string`

2. **src/email_sender.py** - Azure Communication Services wrapper
   - `AzureEmailSender` handles email operations
   - `send_wind_farm_alert()` sends formatted alerts
   - Returns `EmailResult` dataclass (success/failure)

3. **src/wind_farm_monitor.py** - Main monitoring job
   - Loads config → Checks status → Sends alerts
   - `check_wind_farm_status()` is placeholder for monitoring logic
   - Designed for cron execution

**Data flow:** `.env` → Pydantic validation → AzureEmailSender → Azure Communication Services

## Customization

Replace the TODO in `src/wind_farm_monitor.py:22` (`check_wind_farm_status()`) with actual monitoring logic.

## Configuration

All settings via environment variables in `.env`:
- `AZURE_COMM_SERVICES_KEY` - Connection string from Azure Portal
- `AZURE_DOMAIN` - Azure managed domain (*.azurecomm.net)
- `ALERT_RECIPIENTS` - Comma-separated email addresses
- `MAX_RETRIES`, `TIMEOUT_SECONDS` - Optional overrides

## Production

Typical cron setup:
```bash
0 * * * * cd /path/to/Azure-Email && python -m src.wind_farm_monitor >> /var/log/wind_farm.log 2>&1
```

## Logging

Rich logging configured throughout:
- INFO level by default (monitoring job)
- DEBUG level in tests/test_email.py
- Rich tracebacks with locals on errors