# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Email alerting system for wind farm operational failures using Azure Communication Services. Python 3.13+ with Pydantic configuration and Rich logging.

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── email_config.py       # Pydantic settings & configuration (loads from os.environ)
│   ├── email_sender.py       # Azure Communication Services wrapper
│   ├── models.py             # Shared data models (WindFarmStatus)
│   ├── wind_farm_monitor.py  # Main monitoring script (cron job)
│   └── templates/
│       └── wind_farm_status_alert.html  # HTML email template
├── tests/
│   ├── __init__.py
│   └── test_email.py         # Email functionality tests
├── .env.example              # Reference for required environment variables
└── pyproject.toml            # Project configuration
```

## Quick Start

```bash
# Install dependencies
uv sync

# Set required environment variables
export AZURE_COMM_SERVICES_KEY="endpoint=https://...;accesskey=..."
export AZURE_DOMAIN="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.azurecomm.net"
export ALERT_RECIPIENTS="admin@example.com,ops@example.com"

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

**Four-layer design:**

1. **src/models.py** - Data models
   - `WindFarmStatus` dataclass defines operational parameters
   - Contains fields: farm_name, num_turbines, active/reactive power, power factor, cause_of_failure
   - Shared across email_sender and wind_farm_monitor modules

2. **src/email_config.py** - Pydantic Settings for environment configuration
   - Loads from `os.environ` with automatic validation
   - `load_email_config()` returns validated `EmailConfig` instance
   - Key properties: `sender_address`, `recipient_list`, `connection_string`

3. **src/email_sender.py** - Azure Communication Services wrapper
   - `AzureEmailSender` handles email operations
   - Two send methods:
     - `send_alert_email()` - Plain text emails (basic alerts)
     - `send_wind_farm_status_alert()` - HTML-formatted status alerts with WindFarmStatus data
   - Returns `EmailResult` dataclass (success/failure)
   - Uses HTML templates from `src/templates/wind_farm_status_alert.html`

4. **src/wind_farm_monitor.py** - Main monitoring job
   - Loads config → Checks status → Sends alerts
   - `check_wind_farm_status()` currently generates random test data (replace with real monitoring)
   - `main()` orchestrates the monitoring workflow
   - Designed for cron execution

**Data flow:** `os.environ` → Pydantic validation → WindFarmStatus → AzureEmailSender → Azure Communication Services

## Customization

Replace `check_wind_farm_status()` in `src/wind_farm_monitor.py:24` with actual monitoring logic. Currently generates random test data for demonstration purposes.

## Configuration

All configuration is loaded from **environment variables** (`os.environ`).

**Required environment variables:**
- `AZURE_COMM_SERVICES_KEY` - Connection string from Azure Portal (format: `endpoint=https://...;accesskey=...`)
- `AZURE_DOMAIN` - Azure managed domain (`*.azurecomm.net`)
- `ALERT_RECIPIENTS` - Comma-separated email addresses

**Optional environment variables:**
- `MAX_RETRIES` - Maximum retry attempts (default: 3)
- `TIMEOUT_SECONDS` - Timeout for email operations (default: 30)

**For testing:**
Set `ALERT_RECIPIENTS` to test email addresses to avoid sending to production recipients:
```bash
export ALERT_RECIPIENTS="test@example.com,dev@example.com"
python -m tests.test_email
```

**For production:**
Set `ALERT_RECIPIENTS` to production email addresses:
```bash
export ALERT_RECIPIENTS="admin@company.com,ops@company.com"
python -m src.wind_farm_monitor
```

See `.env.example` for reference configuration format.

## Production

Typical cron setup (ensure environment variables are set):
```bash
# Option 1: Set variables in crontab
AZURE_COMM_SERVICES_KEY=endpoint=https://...;accesskey=...
AZURE_DOMAIN=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.azurecomm.net
ALERT_RECIPIENTS=admin@company.com,ops@company.com
0 * * * * cd /path/to/Azure-Email && python -m src.wind_farm_monitor >> /var/log/wind_farm.log 2>&1

# Option 2: Source from script
0 * * * * . /path/to/env-vars.sh && cd /path/to/Azure-Email && python -m src.wind_farm_monitor >> /var/log/wind_farm.log 2>&1
```

## Logging

Rich logging configured throughout:
- INFO level by default (monitoring job)
- DEBUG level in tests/test_email.py
- Rich tracebacks with locals on errors