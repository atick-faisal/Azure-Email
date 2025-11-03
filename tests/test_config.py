# test_config.py
"""Unit tests for email configuration."""
import os
import pytest
from pydantic import ValidationError
from src.email_config import EmailConfig, load_email_config


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up mock environment variables for testing."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "endpoint=https://test.azure.com/;accesskey=testkey123")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", "test1@example.com,test2@example.com")
    monkeypatch.setenv("MAX_RETRIES", "5")
    monkeypatch.setenv("TIMEOUT_SECONDS", "60")


@pytest.fixture
def minimal_env_vars(monkeypatch):
    """Set up minimal required environment variables."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "endpoint=https://test.azure.com/;accesskey=testkey123")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", "test@example.com")


def test_email_config_loads_from_environment(mock_env_vars):
    """Test that EmailConfig loads correctly from environment variables."""
    config = EmailConfig()

    assert config.azure_comm_services_key == "endpoint=https://test.azure.com/;accesskey=testkey123"
    assert config.azure_domain == "test-domain.azurecomm.net"
    assert config.alert_recipients == "test1@example.com,test2@example.com"
    assert config.max_retries == 5
    assert config.timeout_seconds == 60


def test_email_config_with_defaults(minimal_env_vars):
    """Test that EmailConfig uses default values when optional vars are missing."""
    config = EmailConfig()

    assert config.max_retries == 3  # default
    assert config.timeout_seconds == 30  # default


def test_email_config_sender_address(mock_env_vars):
    """Test that sender_address property is constructed correctly."""
    config = EmailConfig()
    assert config.sender_address == "DoNotReply@test-domain.azurecomm.net"


def test_email_config_recipient_list(mock_env_vars):
    """Test that recipient_list property parses comma-separated emails."""
    config = EmailConfig()
    recipients = config.recipient_list

    assert len(recipients) == 2
    assert "test1@example.com" in recipients
    assert "test2@example.com" in recipients


def test_email_config_recipient_list_strips_whitespace(monkeypatch):
    """Test that recipient_list strips whitespace from emails."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "endpoint=https://test.azure.com/;accesskey=testkey123")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", " test1@example.com , test2@example.com ")

    config = EmailConfig()
    recipients = config.recipient_list

    assert recipients == ["test1@example.com", "test2@example.com"]


def test_email_config_empty_recipients(monkeypatch):
    """Test that empty recipients returns empty list."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "endpoint=https://test.azure.com/;accesskey=testkey123")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", "")

    config = EmailConfig()
    assert config.recipient_list == []


def test_email_config_connection_string_alias(mock_env_vars):
    """Test that connection_string property is an alias for azure_comm_services_key."""
    config = EmailConfig()
    assert config.connection_string == config.azure_comm_services_key


def test_email_config_validates_connection_string_format(monkeypatch):
    """Test that invalid connection string format raises validation error."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "invalid-format")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", "test@example.com")

    with pytest.raises(ValidationError) as exc_info:
        EmailConfig()

    assert "Invalid connection string format" in str(exc_info.value)


def test_email_config_validates_empty_connection_string(monkeypatch):
    """Test that empty connection string raises validation error."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "")
    monkeypatch.setenv("AZURE_DOMAIN", "test-domain.azurecomm.net")
    monkeypatch.setenv("ALERT_RECIPIENTS", "test@example.com")

    with pytest.raises(ValidationError):
        EmailConfig()


def test_email_config_missing_required_vars():
    """Test that missing required environment variables raises validation error."""
    # Clear any existing env vars
    for key in ["AZURE_COMM_SERVICES_KEY", "AZURE_DOMAIN", "ALERT_RECIPIENTS"]:
        if key in os.environ:
            del os.environ[key]

    with pytest.raises(ValidationError):
        EmailConfig()


def test_email_config_domain_strips_protocol(monkeypatch):
    """Test that domain strips protocol and path."""
    monkeypatch.setenv("AZURE_COMM_SERVICES_KEY", "endpoint=https://test.azure.com/;accesskey=testkey123")
    monkeypatch.setenv("AZURE_DOMAIN", "https://test-domain.azurecomm.net/")
    monkeypatch.setenv("ALERT_RECIPIENTS", "test@example.com")

    config = EmailConfig()
    assert config.azure_domain == "test-domain.azurecomm.net"


def test_load_email_config_function(mock_env_vars):
    """Test that load_email_config() wrapper function works correctly."""
    config = load_email_config()

    assert isinstance(config, EmailConfig)
    assert config.azure_comm_services_key == "endpoint=https://test.azure.com/;accesskey=testkey123"
    assert config.sender_address == "DoNotReply@test-domain.azurecomm.net"


def test_load_email_config_logs_configuration(mock_env_vars, caplog):
    """Test that load_email_config() logs configuration summary."""
    import logging
    caplog.set_level(logging.DEBUG)

    _ = load_email_config()

    assert "Loading email configuration from environment variables" in caplog.text
    assert "Configuration loaded and validated successfully" in caplog.text
    assert "Email Configuration:" in caplog.text
