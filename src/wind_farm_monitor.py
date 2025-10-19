# wind_farm_monitor.py
import logging
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler
from pydantic import ValidationError

from src.email_config import load_email_config
from src.email_sender import AzureEmailSender

# Setup logging
console = Console()
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(console=console, rich_tracebacks=True)],
)
logger = logging.getLogger(__name__)


def check_wind_farm_status() -> Optional[dict]:
    """Check wind farm operational status.

    Returns:
        Dictionary with failure details if failure detected, None otherwise
    """
    logger.info("Checking wind farm operational status")

    # TODO: Replace with your actual monitoring logic
    # This is where you check your wind farm data/sensors/APIs

    # Example: Check if turbines are operational
    # turbine_status = get_turbine_status_from_api()
    # if turbine_status['operational'] == False:
    #     return {
    #         'farm_name': 'North Wind Farm',
    #         'failure_type': 'Turbine Shutdown',
    #         'details': f"Turbine {turbine_status['turbine_id']} stopped unexpectedly"
    #     }

    logger.debug("All systems operational")
    return None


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
        failure = check_wind_farm_status()

        if failure:
            logger.warning(f"Failure detected: {failure['failure_type']}")

            # Send alert email using recipient list from config
            result = email_sender.send_wind_farm_alert(
                farm_name=failure["farm_name"],
                failure_type=failure["failure_type"],
                details=failure["details"],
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
