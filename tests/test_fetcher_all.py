import pytest
from unittest.mock import Mock, patch
from fetcher import fetch_all_tomcat_versions


@patch('fetcher.requests.get')
def test_fetch_all_tomcat_versions_success(mock_get):
    """Test successful fetch of all Tomcat versions."""
    # Mock first request (directory listing)
    mock_response1 = Mock()
    mock_response1.text = '''
    <html>
        <a href="v10.1.48/">v10.1.48/</a>
        <a href="v10.1.49/">v10.1.49/</a>
        <a href="v10.1.50/">v10.1.50/</a>
    </html>
    '''
    mock_response1.raise_for_status = Mock()

    # Mock bin directory responses
    mock_response2 = Mock()
    mock_response2.text = '''
    <html>
        <a href="apache-tomcat-10.1.48.tar.gz">apache-tomcat-10.1.48.tar.gz</a>
    </html>
    '''
    mock_response2.raise_for_status = Mock()

    mock_response3 = Mock()
    mock_response3.text = '''
    <html>
        <a href="apache-tomcat-10.1.49.tar.gz">apache-tomcat-10.1.49.tar.gz</a>
    </html>
    '''
    mock_response3.raise_for_status = Mock()

    mock_response4 = Mock()
    mock_response4.text = '''
    <html>
        <a href="apache-tomcat-10.1.50.tar.gz">apache-tomcat-10.1.50.tar.gz</a>
    </html>
    '''
    mock_response4.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2, mock_response3, mock_response4]

    result = fetch_all_tomcat_versions("https://example.com/tomcat-10/")

    assert len(result) == 3
    assert result[0]['version'] == "10.1.48"
    assert result[1]['version'] == "10.1.49"
    assert result[2]['version'] == "10.1.50"
    assert all('sha512_url' in v for v in result)


@patch('fetcher.requests.get')
def test_fetch_all_tomcat_versions_no_versions(mock_get):
    """Test when no version folders are found."""
    mock_response = Mock()
    mock_response.text = '<html><a href="KEYS">KEYS</a></html>'
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    result = fetch_all_tomcat_versions("https://example.com/tomcat-10/")

    assert result == []


@patch('fetcher.requests.get')
def test_fetch_all_tomcat_versions_network_error(mock_get):
    """Test handling of network errors."""
    mock_get.side_effect = Exception("Network error")

    result = fetch_all_tomcat_versions("https://example.com/tomcat-10/")

    assert result == []


@patch('fetcher.requests.get')
def test_fetch_all_tomcat_versions_skip_invalid(mock_get):
    """Test skipping versions with no valid tar.gz files."""
    mock_response1 = Mock()
    mock_response1.text = '''
    <html>
        <a href="v10.1.49/">v10.1.49/</a>
        <a href="v10.1.50/">v10.1.50/</a>
    </html>
    '''
    mock_response1.raise_for_status = Mock()

    # First version has valid file
    mock_response2 = Mock()
    mock_response2.text = '''
    <html>
        <a href="apache-tomcat-10.1.49.tar.gz">apache-tomcat-10.1.49.tar.gz</a>
    </html>
    '''
    mock_response2.raise_for_status = Mock()

    # Second version has no valid files (only src)
    mock_response3 = Mock()
    mock_response3.text = '''
    <html>
        <a href="apache-tomcat-10.1.50-src.tar.gz">apache-tomcat-10.1.50-src.tar.gz</a>
    </html>
    '''
    mock_response3.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2, mock_response3]

    result = fetch_all_tomcat_versions("https://example.com/tomcat-10/")

    assert len(result) == 1
    assert result[0]['version'] == "10.1.49"
