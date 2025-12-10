import pytest
from pathlib import Path
from unittest.mock import Mock, patch, mock_open
from downloader import download_file, verify_sha512


def test_verify_sha512_success(tmp_path):
    """Test successful SHA512 verification."""
    test_file = tmp_path / "test.tar.gz"
    test_file.write_text("test content")

    # Calculate actual SHA512
    import hashlib
    sha512_hash = hashlib.sha512()
    sha512_hash.update(b"test content")
    expected_checksum = sha512_hash.hexdigest()

    sha512_file = tmp_path / "test.tar.gz.sha512"
    sha512_file.write_text(f"{expected_checksum} *test.tar.gz")

    assert verify_sha512(test_file, sha512_file) is True


def test_verify_sha512_failure(tmp_path):
    """Test failed SHA512 verification."""
    test_file = tmp_path / "test.tar.gz"
    test_file.write_text("test content")

    sha512_file = tmp_path / "test.tar.gz.sha512"
    sha512_file.write_text("invalid_checksum *test.tar.gz")

    assert verify_sha512(test_file, sha512_file) is False


def test_verify_sha512_error(tmp_path):
    """Test SHA512 verification error handling."""
    test_file = tmp_path / "nonexistent.tar.gz"
    sha512_file = tmp_path / "test.tar.gz.sha512"
    sha512_file.write_text("checksum")

    assert verify_sha512(test_file, sha512_file) is False


@patch('downloader.requests.get')
def test_download_file_success_without_sha512(mock_get, tmp_path):
    """Test successful file download without SHA512."""
    mock_response = Mock()
    mock_response.iter_content = Mock(return_value=[b"test", b"data"])
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    result = download_file(
        "https://example.com/file.tar.gz",
        tmp_path,
        "file.tar.gz"
    )

    assert result is True
    assert (tmp_path / "file.tar.gz").exists()


@patch('downloader.verify_sha512')
@patch('downloader.requests.get')
def test_download_file_with_sha512_success(mock_get, mock_verify, tmp_path):
    """Test successful file download with SHA512 verification."""
    # Mock main file download
    mock_response1 = Mock()
    mock_response1.iter_content = Mock(return_value=[b"test", b"data"])
    mock_response1.raise_for_status = Mock()

    # Mock SHA512 file download
    mock_response2 = Mock()
    mock_response2.text = "checksum *file.tar.gz"
    mock_response2.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2]
    mock_verify.return_value = True

    result = download_file(
        "https://example.com/file.tar.gz",
        tmp_path,
        "file.tar.gz",
        "https://example.com/file.tar.gz.sha512"
    )

    assert result is True
    assert (tmp_path / "file.tar.gz").exists()
    assert (tmp_path / "file.tar.gz.sha512").exists()


@patch('downloader.verify_sha512')
@patch('downloader.requests.get')
def test_download_file_sha512_verification_failed(mock_get, mock_verify, tmp_path):
    """Test download failure when SHA512 verification fails."""
    mock_response1 = Mock()
    mock_response1.iter_content = Mock(return_value=[b"test"])
    mock_response1.raise_for_status = Mock()

    mock_response2 = Mock()
    mock_response2.text = "checksum"
    mock_response2.raise_for_status = Mock()

    mock_get.side_effect = [mock_response1, mock_response2]
    mock_verify.return_value = False

    result = download_file(
        "https://example.com/file.tar.gz",
        tmp_path,
        "file.tar.gz",
        "https://example.com/file.tar.gz.sha512"
    )

    assert result is False


@patch('downloader.requests.get')
def test_download_file_network_error(mock_get, tmp_path):
    """Test download failure due to network error."""
    mock_get.side_effect = Exception("Network error")

    result = download_file(
        "https://example.com/file.tar.gz",
        tmp_path,
        "file.tar.gz"
    )

    assert result is False


@patch('downloader.requests.get')
def test_download_file_creates_directory(mock_get, tmp_path):
    """Test that download creates directory if it doesn't exist."""
    mock_response = Mock()
    mock_response.iter_content = Mock(return_value=[b"data"])
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response

    download_dir = tmp_path / "new_dir"
    result = download_file(
        "https://example.com/file.tar.gz",
        download_dir,
        "file.tar.gz"
    )

    assert result is True
    assert download_dir.exists()
    assert (download_dir / "file.tar.gz").exists()
