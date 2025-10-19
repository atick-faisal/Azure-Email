# email_sender.py
from dataclasses import dataclass
from typing import Optional
import logging
from azure.communication.email import EmailClient
from azure.core.exceptions import AzureError
from datetime import datetime

from rich.console import Console
from rich.logging import RichHandler

# Setup rich logging
console = Console()
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(console=console, rich_tracebacks=True)],
)
logger = logging.getLogger(__name__)


@dataclass
class EmailMessage:
    """Represents an email message to be sent."""

    subject: str
    body: str
    recipients: list[str]
    sender: str


@dataclass
class EmailResult:
    """Result of email sending operation."""

    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None


class AzureEmailSender:
    """Handles sending emails via Azure Communication Services."""

    def __init__(self, connection_string: str, default_sender: str):
        """Initialize email sender with Azure credentials.

        Args:
            connection_string: Azure Communication Services connection string
            default_sender: Default sender email address
        """
        logger.info("Initializing Azure Email Sender")
        self.connection_string = connection_string
        self.default_sender = default_sender
        self.client = EmailClient.from_connection_string(connection_string)
        logger.debug(f"Email client initialized with sender: {default_sender}")

    def send_alert_email(
        self,
        subject: str,
        body: str,
        recipients: list[str],
        sender: Optional[str] = None,
    ) -> EmailResult:
        """Send an alert email to specified recipients.

        Args:
            subject: Email subject line
            body: Email body content (plain text)
            recipients: List of recipient email addresses
            sender: Sender email address (uses default if not specified)

        Returns:
            EmailResult with success status and details
        """
        sender = sender or self.default_sender

        logger.info(
            f"Preparing to send email: '{subject}' to {len(recipients)} recipients"
        )
        logger.debug(f"Recipients: {recipients}")

        try:
            # Prepare email message
            message = {
                "senderAddress": sender,
                "recipients": {
                    "to": [{"address": recipient} for recipient in recipients],
                },
                "content": {
                    "subject": subject,
                    "plainText": body,
                },
            }

            logger.debug("Sending email via Azure Communication Services")

            # Send email
            poller = self.client.begin_send(message)

            logger.debug("Waiting for email send operation to complete")
            result = poller.result()

            logger.info(f"Email sent successfully. Message ID: {result['id']}")
            logger.debug(f"Email status: {result['status']}")

            return EmailResult(success=True, message_id=result["id"])

        except AzureError as e:
            logger.error(f"Azure error while sending email: {e}")
            return EmailResult(success=False, error=f"Azure error: {str(e)}")

        except Exception as e:
            logger.error(f"Unexpected error while sending email: {e}")
            return EmailResult(success=False, error=f"Unexpected error: {str(e)}")

    def send_wind_farm_alert(
        self, farm_name: str, failure_type: str, details: str, recipients: list[str]
    ) -> EmailResult:
        """Send a wind farm operational failure alert.

        Args:
            farm_name: Name of the wind farm
            failure_type: Type of failure (e.g., 'Turbine Shutdown', 'Grid Connection Lost')
            details: Detailed failure information
            recipients: List of recipient email addresses

        Returns:
            EmailResult with success status
        """
        logger.info(f"Sending wind farm alert for {farm_name}: {failure_type}")

        subject = f"ALERT: {farm_name} - {failure_type}"

        body = f"""Wind Farm Operational Alert

Farm: {farm_name}
Failure Type: {failure_type}
Timestamp: {self._get_current_timestamp()}

Details:
{details}

---
This is an automated alert from your wind farm monitoring system.
"""

        return self.send_alert_email(subject=subject, body=body, recipients=recipients)

    @staticmethod
    def _get_current_timestamp() -> str:
        """Get current timestamp as formatted string."""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
