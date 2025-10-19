# email_sender.py
from dataclasses import dataclass
from typing import Optional
import logging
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

    def send_wind_farm_status_alert(
        self, status: WindFarmStatus, recipients: list[str]
    ) -> EmailResult:
        """Send a wind farm status alert with detailed operational data.

        Args:
            status: WindFarmStatus dataclass with operational parameters
            recipients: List of recipient email addresses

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

        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
            font-weight: 600;
        }}
        .status-badge {{
            display: inline-block;
            background-color: {status_color};
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 14px;
            margin-top: 10px;
        }}
        .content {{
            padding: 30px;
        }}
        .farm-info {{
            background-color: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 15px 20px;
            margin-bottom: 25px;
            border-radius: 4px;
        }}
        .farm-info h2 {{
            margin: 0 0 10px 0;
            color: #667eea;
            font-size: 20px;
        }}
        .farm-info p {{
            margin: 5px 0;
            color: #666;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 25px;
        }}
        .metric-card {{
            background-color: #f8f9fa;
            border-radius: 8px;
            padding: 20px;
            border: 1px solid #e9ecef;
        }}
        .metric-label {{
            font-size: 12px;
            color: #6c757d;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 600;
            margin-bottom: 5px;
        }}
        .metric-value {{
            font-size: 24px;
            font-weight: 700;
            color: #333;
            margin: 5px 0;
        }}
        .metric-unit {{
            font-size: 14px;
            color: #6c757d;
            font-weight: 400;
        }}
        .pf-section {{
            background-color: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px 20px;
            margin-bottom: 25px;
            border-radius: 4px;
        }}
        .pf-section h3 {{
            margin: 0 0 10px 0;
            color: #856404;
            font-size: 16px;
        }}
        .pf-status {{
            display: inline-block;
            background-color: {pf_color};
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }}
        .failure-alert {{
            background-color: #f8d7da;
            border-left: 4px solid #dc3545;
            padding: 15px 20px;
            margin-bottom: 25px;
            border-radius: 4px;
        }}
        .failure-alert h3 {{
            margin: 0 0 10px 0;
            color: #721c24;
            font-size: 18px;
        }}
        .failure-alert p {{
            margin: 0;
            color: #721c24;
            font-size: 15px;
        }}
        .action-required {{
            background-color: #fff3cd;
            border: 2px solid #ffc107;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 25px;
        }}
        .action-required h3 {{
            margin: 0 0 10px 0;
            color: #856404;
            font-size: 16px;
        }}
        .action-required ul {{
            margin: 10px 0;
            padding-left: 20px;
        }}
        .action-required li {{
            color: #856404;
            margin: 5px 0;
        }}
        .footer {{
            background-color: #f8f9fa;
            padding: 20px 30px;
            border-top: 1px solid #e9ecef;
            font-size: 13px;
            color: #6c757d;
        }}
        .timestamp {{
            color: #6c757d;
            font-size: 14px;
            margin-top: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{status_icon} Wind Farm Monitoring System</h1>
            <div class="status-badge">{status_badge}</div>
        </div>

        <div class="content">
            <div class="farm-info">
                <h2>{status.farm_name}</h2>
                <p><strong>Total Turbines:</strong> {status.num_turbines}</p>
                <p class="timestamp"><strong>Timestamp:</strong> {
            self._get_current_timestamp()
        }</p>
            </div>

            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-label">Active Power</div>
                    <div class="metric-value">{
            status.active_power_kwh:,.2f} <span class="metric-unit">kWh</span></div>
                </div>

                <div class="metric-card">
                    <div class="metric-label">Reactive Power</div>
                    <div class="metric-value">{
            status.reactive_power_kvarh:,.2f} <span class="metric-unit">kVArh</span></div>
                </div>

                <div class="metric-card">
                    <div class="metric-label">Power Factor</div>
                    <div class="metric-value">{status.estimated_power_factor:.3f}</div>
                </div>
            </div>

            <div class="pf-section">
                <h3>Power Factor Status</h3>
                <p>
                    <strong>Current:</strong> {status.estimated_power_factor:.3f}
                    <span class="pf-status">{pf_status}</span>
                </p>
                <p><strong>Allowed Range:</strong> {status.allowed_pf_min:.2f} - {
            status.allowed_pf_max:.2f}</p>
            </div>

            {
            ""
            if not status.cause_of_failure
            else f'''
            <div class="failure-alert">
                <h3>⚠️  Failure Details</h3>
                <p>{status.cause_of_failure}</p>
            </div>

            <div class="action-required">
                <h3>📋 Action Required</h3>
                <ul>
                    <li>Immediately review the affected system components</li>
                    <li>Check SCADA system for detailed turbine diagnostics</li>
                    <li>Verify grid connection status and power quality parameters</li>
                    <li>Contact maintenance team if issue persists</li>
                    <li>Document all corrective actions taken</li>
                </ul>
            </div>
            '''
        }
        </div>

        <div class="footer">
            <p><strong>Wind Farm Monitoring System</strong></p>
            <p>This is an automated alert generated by your wind farm operational monitoring system.</p>
            <p>For support or questions, contact your system administrator.</p>
        </div>
    </div>
</body>
</html>
"""

        # Prepare email message with HTML content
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
