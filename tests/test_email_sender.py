# test_email_sender.py
"""Unit tests for email sender."""
import pytest
from unittest.mock import Mock, patch
from src.email_sender import AzureEmailSender, EmailResult, EmailMessage
from src.models import WindFarmStatus
from azure.core.exceptions import AzureError


@pytest.fixture
def mock_email_client():
    """Create a mock Azure EmailClient."""
    with patch('src.email_sender.EmailClient') as mock_client:
        mock_instance = Mock()
        mock_client.from_connection_string.return_value = mock_instance

        # Mock the poller and result
        mock_poller = Mock()
        mock_poller.result.return_value = {
            'id': 'test-message-id-123',
            'status': 'Queued'
        }
        mock_instance.begin_send.return_value = mock_poller

        yield mock_instance


def test_azure_email_sender_initialization():
    """Test that AzureEmailSender initializes correctly."""
    with patch('src.email_sender.EmailClient.from_connection_string'):
        sender = AzureEmailSender(
            connection_string="endpoint=https://test.azure.com/;accesskey=test",
            default_sender="test@test.com"
        )

        assert sender.connection_string == "endpoint=https://test.azure.com/;accesskey=test"
        assert sender.default_sender == "test@test.com"


def test_send_alert_email_success(mock_email_client):
    """Test sending a plain text alert email successfully."""
    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="sender@test.com"
    )

    result = sender.send_alert_email(
        subject="Test Alert",
        body="This is a test",
        recipients=["recipient@test.com"]
    )

    assert result.success is True
    assert result.message_id == "test-message-id-123"
    assert result.error is None

    # Verify the email client was called correctly
    mock_email_client.begin_send.assert_called_once()
    call_args = mock_email_client.begin_send.call_args[0][0]
    assert call_args['senderAddress'] == "sender@test.com"
    assert call_args['content']['subject'] == "Test Alert"
    assert call_args['content']['plainText'] == "This is a test"


def test_send_alert_email_with_custom_sender(mock_email_client):
    """Test sending email with custom sender address."""
    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="default@test.com"
    )

    result = sender.send_alert_email(
        subject="Test",
        body="Test body",
        recipients=["recipient@test.com"],
        sender="custom@test.com"
    )

    assert result.success is True
    call_args = mock_email_client.begin_send.call_args[0][0]
    assert call_args['senderAddress'] == "custom@test.com"


def test_send_alert_email_azure_error(mock_email_client):
    """Test handling of Azure errors during email send."""
    mock_email_client.begin_send.side_effect = AzureError("Azure service error")

    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="sender@test.com"
    )

    result = sender.send_alert_email(
        subject="Test",
        body="Test",
        recipients=["recipient@test.com"]
    )

    assert result.success is False
    assert result.message_id is None
    assert "Azure error" in result.error


def test_send_alert_email_unexpected_error(mock_email_client):
    """Test handling of unexpected errors during email send."""
    mock_email_client.begin_send.side_effect = Exception("Unexpected error")

    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="sender@test.com"
    )

    result = sender.send_alert_email(
        subject="Test",
        body="Test",
        recipients=["recipient@test.com"]
    )

    assert result.success is False
    assert result.message_id is None
    assert "Unexpected error" in result.error


def test_send_wind_farm_status_alert_success(mock_email_client):
    """Test sending wind farm status alert successfully."""
    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="sender@test.com"
    )

    status = WindFarmStatus(
        farm_name="Test Farm",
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
        cause_of_failure="Test failure"
    )

    result = sender.send_wind_farm_status_alert(
        status=status,
        recipients=["recipient@test.com"]
    )

    assert result.success is True
    assert result.message_id == "test-message-id-123"

    # Verify HTML content was sent
    call_args = mock_email_client.begin_send.call_args[0][0]
    assert 'html' in call_args['content']
    assert 'Test Farm' in call_args['content']['html']


def test_send_wind_farm_status_alert_operational(mock_email_client):
    """Test sending status alert for operational (no failure) status."""
    sender = AzureEmailSender(
        connection_string="endpoint=https://test.azure.com/;accesskey=test",
        default_sender="sender@test.com"
    )

    status = WindFarmStatus(
        farm_name="Test Farm",
        num_turbines=25,
        active_energy_kwh=3250.50,
        reactive_energy_kvarh=450.75,
        estimated_power_factor=0.96,
        pf_mode="capacitive",
        pf_set_point=0.98,
        pf_set_point_mode="inductive",
        allowed_pf_min=0.95,
        allowed_pf_min_mode="capacitive",
        allowed_pf_max=1.0,
        allowed_pf_max_mode="inductive",
        cause_of_failure=None
    )

    result = sender.send_wind_farm_status_alert(
        status=status,
        recipients=["recipient@test.com"]
    )

    assert result.success is True
    call_args = mock_email_client.begin_send.call_args[0][0]
    assert "Status Report" in call_args['content']['subject']


def test_email_result_dataclass():
    """Test EmailResult dataclass."""
    # Success result
    success_result = EmailResult(success=True, message_id="test-123")
    assert success_result.success is True
    assert success_result.message_id == "test-123"
    assert success_result.error is None

    # Error result
    error_result = EmailResult(success=False, error="Test error")
    assert error_result.success is False
    assert error_result.message_id is None
    assert error_result.error == "Test error"


def test_email_message_dataclass():
    """Test EmailMessage dataclass."""
    message = EmailMessage(
        subject="Test Subject",
        body="Test Body",
        recipients=["test@example.com"],
        sender="sender@example.com"
    )

    assert message.subject == "Test Subject"
    assert message.body == "Test Body"
    assert message.recipients == ["test@example.com"]
    assert message.sender == "sender@example.com"
