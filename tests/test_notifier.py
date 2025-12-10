import pytest
from unittest.mock import Mock, patch
from notifier import send_mattermost_notification


def test_send_mattermost_notification_no_webhook():
    """Test notification skipped when no webhook URL configured."""
    result = send_mattermost_notification(
        None,
        "10.1.50",
        "apache-tomcat-10.1.50.tar.gz",
        "https://example.com/file.tar.gz"
    )

    assert result is False


def test_send_mattermost_notification_empty_webhook():
    """Test notification skipped when webhook URL is empty."""
    result = send_mattermost_notification(
        "",
        "10.1.50",
        "apache-tomcat-10.1.50.tar.gz",
        "https://example.com/file.tar.gz"
    )

    assert result is False


@patch('notifier.requests.post')
def test_send_mattermost_notification_success(mock_post):
    """Test successful Mattermost notification."""
    mock_response = Mock()
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    result = send_mattermost_notification(
        "https://mattermost.example.com/hooks/xxx",
        "10.1.50",
        "apache-tomcat-10.1.50.tar.gz",
        "https://example.com/file.tar.gz"
    )

    assert result is True
    mock_post.assert_called_once()

    # Verify message content
    call_args = mock_post.call_args
    assert call_args[1]['json']['text'].startswith("### New Apache Tomcat Version Available")
    assert "10.1.50" in call_args[1]['json']['text']
    assert "apache-tomcat-10.1.50.tar.gz" in call_args[1]['json']['text']


@patch('notifier.requests.post')
def test_send_mattermost_notification_network_error(mock_post):
    """Test notification failure due to network error."""
    mock_post.side_effect = Exception("Network error")

    result = send_mattermost_notification(
        "https://mattermost.example.com/hooks/xxx",
        "10.1.50",
        "apache-tomcat-10.1.50.tar.gz",
        "https://example.com/file.tar.gz"
    )

    assert result is False


@patch('notifier.requests.post')
def test_send_mattermost_notification_http_error(mock_post):
    """Test notification failure due to HTTP error."""
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = Exception("HTTP 404")
    mock_post.return_value = mock_response

    result = send_mattermost_notification(
        "https://mattermost.example.com/hooks/xxx",
        "10.1.50",
        "apache-tomcat-10.1.50.tar.gz",
        "https://example.com/file.tar.gz"
    )

    assert result is False
