# email_config.py
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import logging

logger = logging.getLogger(__name__)


class EmailConfig(BaseSettings):
    """Configuration for Azure Communication Services Email.

    Loads configuration from environment variables (os.environ) with validation.
    """

    model_config = SettingsConfigDict(case_sensitive=False, extra="ignore")

    azure_comm_services_key: str = Field(
        description="Azure Communication Services connection string"
    )
    azure_domain: str = Field(description="Azure managed domain for sending emails")
    alert_recipients: str = Field(
        default="",
        description="Comma-separated list of alert recipient email addresses",
    )
    max_retries: int = Field(
        default=3, description="Maximum number of retry attempts for failed email sends"
    )
    timeout_seconds: int = Field(
        default=30, description="Timeout in seconds for email operations"
    )

    @field_validator("azure_comm_services_key")
    @classmethod
    def validate_connection_string(cls, v: str) -> str:
        """Validate that connection string is not empty and has expected format."""
        if not v:
            raise ValueError(
                "Azure Communication Services connection string cannot be empty"
            )

        if not v.startswith("endpoint="):
            raise ValueError(
                "Invalid connection string format. Should start with 'endpoint='"
            )

        logger.debug("Connection string validated successfully")
        return v

    @field_validator("azure_domain")
    @classmethod
    def validate_domain(cls, v: str) -> str:
        """Validate that domain is not empty."""
        if not v:
            raise ValueError("Azure domain cannot be empty")

        # Ensure it's just the domain without protocol or path
        v = v.replace("https://", "").replace("http://", "").strip("/")

        logger.debug(f"Domain validated: {v}")
        return v

    @property
    def sender_address(self) -> str:
        """Construct sender email address from domain.

        Returns:
            Formatted sender email address
        """
        return f"DoNotReply@{self.azure_domain}"

    @property
    def recipient_list(self) -> List[str]:
        """Parse comma-separated recipients into list.

        Returns:
            List of recipient email addresses
        """
        if not self.alert_recipients:
            logger.warning("No alert recipients configured")
            return []

        recipients = [r.strip() for r in self.alert_recipients.split(",") if r.strip()]
        logger.debug(f"Parsed {len(recipients)} recipients from configuration")
        return recipients

    @property
    def connection_string(self) -> str:
        """Alias for azure_comm_services_key for backward compatibility.

        Returns:
            Azure Communication Services connection string
        """
        return self.azure_comm_services_key

    def log_config_summary(self) -> None:
        """Log configuration summary (without sensitive data)."""
        logger.info("Email Configuration:")
        logger.info(f"  Sender Domain: {self.azure_domain}")
        logger.info(f"  Sender Address: {self.sender_address}")
        logger.info(f"  Recipients: {len(self.recipient_list)} configured")
        logger.info(f"  Max Retries: {self.max_retries}")
        logger.info(f"  Timeout: {self.timeout_seconds}s")


def load_email_config() -> EmailConfig:
    """Load and validate email configuration from environment variables.

    Reads configuration from os.environ with automatic validation.

    Returns:
        EmailConfig instance with validated settings

    Raises:
        ValidationError: If configuration is invalid or missing required fields
    """
    logger.info("Loading email configuration from environment variables")

    try:
        config = EmailConfig()

        logger.debug("Configuration loaded and validated successfully")
        config.log_config_summary()
        return config

    except Exception as e:
        logger.error(f"Failed to load email configuration: {e}")
        raise
