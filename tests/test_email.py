# test_email.py
"""Integration test for email functionality.

This test sends a real email using Azure Communication Services.
Run manually with: uv run python -m tests.test_email

Ensure environment variables are set before running:
- AZURE_COMM_SERVICES_KEY
- AZURE_DOMAIN
- ALERT_RECIPIENTS
"""
import logging
from rich.console import Console
from rich.logging import RichHandler

from src.email_config import load_email_config
from src.email_sender import AzureEmailSender
from src.models import WindFarmStatus

# Setup rich logging
console = Console()
logging.basicConfig(
    level=logging.DEBUG,
    format="%(message)s",
    handlers=[RichHandler(console=console, rich_tracebacks=True)],
)


def test_email_integration() -> None:
    """Integration test for email functionality with Pydantic configuration.

    This is a manual integration test that sends a real email.
    Loads configuration from environment variables (os.environ).
    Set environment variables before running this test.
    """
    console.print("\n[bold blue]Testing Email Configuration[/bold blue]\n")

    try:
        # Load config from environment variables
        console.print(
            "[yellow]Loading configuration from environment variables...[/yellow]\n"
        )
        config = load_email_config()

        console.print("[green]✓ Config loaded and validated[/green]")

        # Display config (Pydantic automatically logs)
        console.print("\n[cyan]Configuration Summary:[/cyan]")
        console.print(f"  Sender: {config.sender_address}")
        console.print(f"  Domain: {config.azure_domain}")
        console.print(f"  Recipients: {config.recipient_list}")
        console.print(f"  Max Retries: {config.max_retries}")
        console.print(f"  Timeout: {config.timeout_seconds}s\n")

        # Initialize sender
        console.print("[yellow]Initializing email sender...[/yellow]")
        sender = AzureEmailSender(
            connection_string=config.connection_string,
            default_sender=config.sender_address,
        )
        console.print("[green]✓ Email sender initialized[/green]\n")

        # Send test email with status data
        console.print("[yellow]Sending test email...[/yellow]")

        # Create test status with a simulated failure
        test_status = WindFarmStatus(
            farm_name="Test Wind Farm",
            num_turbines=25,
            active_energy_kwh=3250.50,
            reactive_energy_kvarh=450.75,
            estimated_power_factor=0.92,
            pf_mode="inductive",
            pf_set_point=0.98,
            pf_set_point_mode="capacitive",
            allowed_pf_min=0.95,
            allowed_pf_min_mode="inductive",
            allowed_pf_max=1.0,
            allowed_pf_max_mode="capacitive",
            cause_of_failure="Test Alert - Email functionality verification",
        )

        result = sender.send_wind_farm_status_alert(
            status=test_status,
            recipients=config.recipient_list,
        )

        if result.success:
            console.print("\n[bold green]✓ Test email sent successfully![/bold green]")
            console.print(f"[dim]Message ID: {result.message_id}[/dim]")
        else:
            console.print("\n[bold red]✗ Failed to send email[/bold red]")
            console.print(f"[red]Error: {result.error}[/red]")

    except Exception:
        console.print("\n[bold red]✗ Test failed with error:[/bold red]")
        console.print_exception(show_locals=True)


if __name__ == "__main__":
    test_email_integration()
