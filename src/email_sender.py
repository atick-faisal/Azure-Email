# email_sender.py
from dataclasses import dataclass
from typing import Optional
import logging
import base64
from pathlib import Path
from azure.communication.email import EmailClient
from azure.core.exceptions import AzureError
from datetime import datetime

from rich.console import Console
from rich.logging import RichHandler

from src.models import WindFarmStatus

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

    def send_wind_farm_status_alert(
        self, status: WindFarmStatus, recipients: list[str], dashboard_url: str = "https://dashboard.example.com"
    ) -> EmailResult:
        """Send a wind farm status alert with detailed operational data.

        Args:
            status: WindFarmStatus dataclass with operational parameters
            recipients: List of recipient email addresses
            dashboard_url: URL to company dashboard (default: placeholder)

        Returns:
            EmailResult with success status
        """

        logger.info(
            f"Sending wind farm status alert for {status.farm_name}: {status.cause_of_failure or 'Normal Operations'}"
        )

        subject = f"⚠️  ALERT: {status.farm_name} - Power System Issue Detected"
        if not status.cause_of_failure:
            subject = f"✓ Status Report: {status.farm_name} - Normal Operations"

        # Determine status color and badge
        if status.cause_of_failure:
            status_color = "#dc3545"  # Red
            status_badge = "FAILURE DETECTED"
            status_icon = "⚠️"
        else:
            status_color = "#28a745"  # Green
            status_badge = "OPERATIONAL"
            status_icon = "✓"

        # Check if power factor is out of range
        pf_status = "NORMAL"
        pf_color = "#28a745"
        if status.estimated_power_factor < status.allowed_pf_min:
            pf_status = "BELOW MINIMUM"
            pf_color = "#dc3545"
        elif status.estimated_power_factor > status.allowed_pf_max:
            pf_status = "ABOVE MAXIMUM"
            pf_color = "#ffc107"

        # Build failure section HTML if needed
        failure_section = ""
        if status.cause_of_failure:
            failure_section = f"""
            <table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f8d7da" style="border-left: 4px solid #dc3545; margin-bottom: 15px;">
                <tr>
                    <td style="padding: 15px 20px;">
                        <h3 style="margin: 0 0 10px 0; color: #721c24; font-size: 16px;">⚠️  Failure Details</h3>
                        <p style="margin: 0; color: #721c24; font-size: 14px;">{status.cause_of_failure}</p>
                    </td>
                </tr>
            </table>

            <table width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#fff3cd" style="border: 2px solid #ffc107;">
                <tr>
                    <td style="padding: 15px 20px;">
                        <h3 style="margin: 0 0 10px 0; color: #856404; font-size: 16px;">📋 Action Required</h3>
                        <ul style="margin: 10px 0; padding-left: 20px;">
                            <li style="color: #856404; margin: 5px 0; font-size: 14px;">Immediately review the affected system components</li>
                            <li style="color: #856404; margin: 5px 0; font-size: 14px;">Check SCADA system for detailed turbine diagnostics</li>
                            <li style="color: #856404; margin: 5px 0; font-size: 14px;">Verify grid connection status and power quality parameters</li>
                            <li style="color: #856404; margin: 5px 0; font-size: 14px;">Contact maintenance team if issue persists</li>
                            <li style="color: #856404; margin: 5px 0; font-size: 14px;">Document all corrective actions taken</li>
                        </ul>
                    </td>
                </tr>
            </table>
            """

        # Load and format HTML template
        template_path = (
            Path(__file__).parent / "templates" / "wind_farm_status_alert.html"
        )
        html_template = template_path.read_text()

        # Format PF range with modes
        pf_range = f"{status.allowed_pf_min:.2f} ({status.allowed_pf_min_mode}) - {status.allowed_pf_max:.2f} ({status.allowed_pf_max_mode})"

        html_body = html_template.format(
            status_color=status_color,
            status_badge=status_badge,
            status_icon=status_icon,
            farm_name=status.farm_name,
            num_turbines=status.num_turbines,
            timestamp=self._get_current_timestamp(),
            active_energy=f"{status.active_energy_kwh:,.2f}",
            reactive_energy=f"{status.reactive_energy_kvarh:,.2f}",
            power_factor=f"{status.estimated_power_factor:.3f}",
            pf_mode=status.pf_mode.capitalize(),
            pf_set_point=f"{status.pf_set_point:.3f}",
            pf_set_point_mode=status.pf_set_point_mode.capitalize(),
            pf_status=pf_status,
            pf_color=pf_color,
            pf_range=pf_range,
            failure_section=failure_section,
            dashboard_url=dashboard_url,
        )

        # Load and encode company logo
        logo_path = Path(__file__).parent / "templates" / "company_logo.png"
        with open(logo_path, "rb") as logo_file:
            logo_b64encoded = base64.b64encode(logo_file.read())

        logger.debug("Company logo loaded and encoded")

        # Prepare email message with HTML content and logo attachment
        try:
            message = {
                "senderAddress": self.default_sender,
                "recipients": {
                    "to": [{"address": recipient} for recipient in recipients],
                },
                "content": {
                    "subject": subject,
                    "html": html_body,
                },
                "attachments": [
                    {
                        "name": "company_logo.png",
                        "contentType": "image/png",
                        "contentInBase64": logo_b64encoded.decode(),
                        "contentId": "company_logo",
                    }
                ],
            }

            logger.debug("Sending HTML email via Azure Communication Services")
            poller = self.client.begin_send(message)
            result = poller.result()

            logger.info(
                f"Status alert email sent successfully. Message ID: {result['id']}"
            )
            return EmailResult(success=True, message_id=result["id"])

        except AzureError as e:
            logger.error(f"Azure error while sending status alert: {e}")
            return EmailResult(success=False, error=f"Azure error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error while sending status alert: {e}")
            return EmailResult(success=False, error=f"Unexpected error: {str(e)}")

    @staticmethod
    def _get_current_timestamp() -> str:
        """Get current timestamp as formatted string."""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
