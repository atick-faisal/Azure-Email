# Wind Farm Alert System

Email alerting system for wind farm operational failures using Azure Communication Services.

## Features

- **Azure Communication Services Email** integration
- **Pydantic Settings** for robust configuration management
- **Rich** logging with beautiful console output
- **Type-safe** Python code with comprehensive type hints
- Automated alerts via cron job

## Prerequisites

- Python 3.10+
- Azure subscription with Communication Services setup
- UV package manager (or pip)

## Azure Setup

1. **Create Communication Services resource** in Azure Portal
2. **Create Email Communication Service** resource
3. **Set up Azure Managed Domain** (instant, no DNS required)
4. **Connect domain** to Communication Services
5. **Get connection string** from Keys section

## Installation

### Using UV (recommended)

```bash
# Sync dependencies
uv sync

# Or add packages individually
uv add azure-communication-email pydantic-settings rich
```

### Using pip

```bash
pip install -r requirements.txt
```

## Configuration

### Production Environment

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your Azure credentials and **production recipients**:
   ```bash
   AZURE_COMM_SERVICES_KEY=endpoint=https://...;accesskey=...
   AZURE_DOMAIN=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.azurecomm.net
   ALERT_RECIPIENTS=admin@yourcompany.com,ops@yourcompany.com
   ```

### Test Environment (IMPORTANT)

To avoid accidentally sending test emails to production recipients:

1. Create a test environment file:
   ```bash
   cp .env.test .env.test
   ```

2. Edit `.env.test` with **test recipients only** (use your personal emails):
   ```bash
   AZURE_COMM_SERVICES_KEY=endpoint=https://...;accesskey=...  # Same as production
   AZURE_DOMAIN=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.azurecomm.net  # Same as production
   ALERT_RECIPIENTS=your-email@test.com,another-test@test.com  # TEST emails only!
   ```

The test script (`tests/test_email.py`) will automatically use `.env.test` if it exists, preventing accidental emails to clients.

## Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── email_config.py       # Pydantic configuration
│   ├── email_sender.py       # Azure email client wrapper
│   └── wind_farm_monitor.py  # Main monitoring script (cron job)
├── tests/
│   ├── __init__.py
│   └── test_email.py         # Email testing script
├── .env                      # Environment variables (not in git)
├── .env.example              # Example environment file
├── pyproject.toml            # UV/project configuration
└── README.md                 # This file
```

## Testing

Run the test script to verify your email setup:

```bash
python -m tests.test_email
```

You should see:
- ✓ Configuration loaded and validated
- ✓ Email sender initialized
- ✓ Test email sent successfully

## Usage

### Manual Execution

```bash
python -m src.wind_farm_monitor
```

### Automated Cron Job

Add to crontab to run every hour:

```bash
crontab -e

# Add this line (adjust paths as needed)
0 * * * * cd /path/to/Azure-Email && /path/to/python -m src.wind_farm_monitor >> /var/log/wind_farm_monitor.log 2>&1
```

### Custom Alert

```python
from src.email_config import load_email_config
from src.email_sender import AzureEmailSender
from src.models import WindFarmStatus

config = load_email_config()
sender = AzureEmailSender(
    connection_string=config.connection_string,
    default_sender=config.sender_address
)

# Create status with operational data
status = WindFarmStatus(
    farm_name="North Wind Farm",
    num_turbines=30,
    active_power_kwh=4250.50,
    reactive_power_kvarh=320.75,
    estimated_power_factor=0.93,
    allowed_pf_min=0.95,
    allowed_pf_max=1.0,
    cause_of_failure="Turbine #7 stopped unexpectedly at 14:23 UTC"
)

result = sender.send_wind_farm_status_alert(
    status=status,
    recipients=config.recipient_list
)

if result.success:
    print(f"Alert sent: {result.message_id}")
```

## Implementing Your Monitoring Logic

Edit `check_wind_farm_status()` in `src/wind_farm_monitor.py`:

```python
def check_wind_farm_status() -> Optional[dict]:
    """Check wind farm operational status."""
    
    # Your monitoring logic here
    turbine_data = fetch_turbine_data_from_api()
    
    if turbine_data['status'] == 'FAILURE':
        return {
            'farm_name': turbine_data['farm_name'],
            'failure_type': turbine_data['failure_type'],
            'details': turbine_data['detailed_info']
        }
    
    return None  # No failures
```

## Logging

The system uses Rich for beautiful, informative logging:

- **INFO**: General operation flow
- **DEBUG**: Detailed step-by-step execution (enable with `logging.DEBUG`)
- **WARNING**: Detected failures
- **ERROR**: Failed operations with full tracebacks

## Future Enhancements

- **HTML Email Templates**: Rich formatting with buttons and styling
- **Custom Domain**: Use your own domain instead of Azure managed domain
- **Retry Logic**: Exponential backoff for failed sends
- **Email Queue**: Reliability improvements for high-volume scenarios
- **Azure Key Vault**: Secure credential storage

## Cost

Azure Communication Services Email includes free emails per month. For low-volume alerts (few per day), you'll likely stay within the free tier.

## Security Notes

- Never commit `.env` file to version control
- Use Azure Key Vault for production credentials
- Rotate connection strings periodically
- Limit recipient list to authorized personnel

## License

MIT