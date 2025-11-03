# wind_farm_monitor.py
import logging
import random
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler
from pydantic import ValidationError

from src.email_config import load_email_config
from src.email_sender import AzureEmailSender
from src.models import WindFarmStatus

# Setup logging
console = Console()
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(console=console, rich_tracebacks=True)],
)
logger = logging.getLogger(__name__)


def check_wind_farm_status() -> Optional[WindFarmStatus]:
    """Check wind farm operational status.

    Returns:
        WindFarmStatus with operational data and optional failure reason
    """
    logger.info("Checking wind farm operational status")

    # Generate random farm data
    farm_names = [
        "North Ridge Wind Farm",
        "Coastal Breeze Station",
        "Mountain Peak Energy",
        "Prairie Wind Complex",
        "Ocean View Turbines",
    ]

    # Random operational parameters
    farm_name = random.choice(farm_names)
    num_turbines = random.randint(10, 50)
    active_energy = round(random.uniform(0, 5000), 2)
    reactive_energy = round(random.uniform(-3000, 3000), 2)
    estimated_pf = round(random.uniform(0.90, 1.0), 3)

    # Random power factor modes
    pf_mode = random.choice(["inductive", "capacitive"])
    pf_set_point = 0.98
    pf_set_point_mode = random.choice(["inductive", "capacitive"])
    allowed_pf_min = 0.95
    allowed_pf_min_mode = random.choice(["inductive", "capacitive"])
    allowed_pf_max = 1.0
    allowed_pf_max_mode = random.choice(["inductive", "capacitive"])

    # Determine if there's a failure (30% chance)
    has_failure = random.random() < 0.3
    cause_of_failure = None

    if has_failure:
        # Randomly select a failure scenario
        failure_scenarios = [
            f"Power factor {estimated_pf} ({pf_mode}) is below allowed minimum {allowed_pf_min}",
            f"Turbine #{random.randint(1, num_turbines)} has stopped unexpectedly",
            "Grid connection instability detected",
            f"Active energy output below expected threshold (current: {active_energy} kWh)",
            "Reactive energy compensation system malfunction",
            f"Communication loss with {random.randint(1, 5)} turbines",
            "Abnormal vibration detected on main bearing",
        ]
        cause_of_failure = random.choice(failure_scenarios)

    status = WindFarmStatus(
        farm_name=farm_name,
        num_turbines=num_turbines,
        active_energy_kwh=active_energy,
        reactive_energy_kvarh=reactive_energy,
        estimated_power_factor=estimated_pf,
        pf_mode=pf_mode,
        pf_set_point=pf_set_point,
        pf_set_point_mode=pf_set_point_mode,
        allowed_pf_min=allowed_pf_min,
        allowed_pf_min_mode=allowed_pf_min_mode,
        allowed_pf_max=allowed_pf_max,
        allowed_pf_max_mode=allowed_pf_max_mode,
        cause_of_failure=cause_of_failure,
    )

    if cause_of_failure:
        logger.warning(f"Failure detected: {cause_of_failure}")
    else:
        logger.info("All systems operational")

    return status


def main() -> None:
    """Main monitoring job - runs every hour via cron."""
    logger.info("=== Wind Farm Monitoring Job Started ===")

    try:
        # Load email configuration (auto-validates)
        logger.debug("Loading email configuration")
        config = load_email_config()

        # Initialize email sender with Pydantic config
        email_sender = AzureEmailSender(
            connection_string=config.connection_string,
            default_sender=config.sender_address,
        )

        # Check for failures
        logger.info("Performing wind farm status check")
        status = check_wind_farm_status()

        if status and status.cause_of_failure:
            logger.warning(f"Failure detected: {status.cause_of_failure}")

            # Send alert email using recipient list from config
            result = email_sender.send_wind_farm_status_alert(
                status=status,
                recipients=config.recipient_list,
            )

            if result.success:
                logger.info(f"Alert email sent successfully (ID: {result.message_id})")
            else:
                logger.error(f"Failed to send alert email: {result.error}")
        else:
            logger.info("No failures detected - no alerts sent")

        logger.info("=== Wind Farm Monitoring Job Completed ===")

    except ValidationError as e:
        logger.error(f"Configuration validation failed: {e}")
        console.print_exception(show_locals=True)
        raise

    except Exception as e:
        logger.error(f"Monitoring job failed with error: {e}")
        console.print_exception(show_locals=True)
        raise


if __name__ == "__main__":
    main()
