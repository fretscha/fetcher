import pytest
from unittest.mock import Mock, patch
from fetcher import fetch_latest_tomcat_version, extract_version


def test_extract_version():
    """Test version extraction from filename."""
    assert extract_version("apache-tomcat-10.1.50.tar.gz") == "10.1.50"
    assert extract_version("apache-tomcat-9.0.113.tar.gz") == "9.0.113"
    assert extract_version("apache-tomcat-11.0.15.tar.gz") == "11.0.15"
    assert extract_version("invalid-filename.tar.gz") == "invalid-filename.tar.gz"


@patch('fetcher.requests.get')
def test_fetch_latest_tomcat_version_success(mock_get):
    """Test successful fetch of latest Tomcat version."""
    # Mock first request (directory listing)
    mock_response1 = Mock()
    mock_response1.text = '''
    <html>
        <a href="v10.1.49/">v10.1.49/</a>
        <a href="v10.1.50/">v10.1.50/</a>
    </html>
    '''
    mock_response1.raise_for_status = Mock()

    # Mock second request (bin directory)
    mock_response2 = Mock()
    mock_response2.text = '''
    <html>
        <a href="apache-tomcat-10.1.50.tar.gz">apache-tomcat-10.1.50.tar.gz</a>
        <a href="apache-tomcat-10.1.50-src.tar.gz">apache-tomcat-10.1.50-src.tar.gz</a>
        <a href="apache-tomcat-10.1.50-fulldocs.tar.gz">apache-tomcat-10.1.50-fulldocs.tar.gz</a>
    </html>
    '''
    mock_response2.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2]

    result = fetch_latest_tomcat_version("https://example.com/tomcat-10/")

    assert result is not None
    assert result['version'] == "10.1.50"
    assert result['filename'] == "apache-tomcat-10.1.50.tar.gz"
    assert "apache-tomcat-10.1.50.tar.gz" in result['download_url']
    assert result['sha512_url'].endswith('.sha512')


@patch('fetcher.requests.get')
def test_fetch_latest_tomcat_version_no_versions(mock_get):
    """Test when no version folders are found."""
    mock_response = Mock()
    mock_response.text = '<html><a href="KEYS">KEYS</a></html>'
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    result = fetch_latest_tomcat_version("https://example.com/tomcat-10/")

    assert result is None


@patch('fetcher.requests.get')
def test_fetch_latest_tomcat_version_no_tar_files(mock_get):
    """Test when no tar.gz files are found."""
    mock_response1 = Mock()
    mock_response1.text = '<html><a href="v10.1.50/">v10.1.50/</a></html>'
    mock_response1.raise_for_status = Mock()

    mock_response2 = Mock()
    mock_response2.text = '<html><a href="README.txt">README.txt</a></html>'
    mock_response2.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2]

    result = fetch_latest_tomcat_version("https://example.com/tomcat-10/")

    assert result is None


@patch('fetcher.requests.get')
def test_fetch_latest_tomcat_version_network_error(mock_get):
    """Test handling of network errors."""
    mock_get.side_effect = Exception("Network error")

    result = fetch_latest_tomcat_version("https://example.com/tomcat-10/")

    assert result is None
