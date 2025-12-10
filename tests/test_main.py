import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from main import main, verify_mode


@patch('main.send_mattermost_notification')
@patch('main.download_file')
@patch('main.fetch_latest_tomcat_version')
@patch('main.VersionTracker')
def test_main_new_version_detected(mock_tracker_class, mock_fetch, mock_download, mock_notify):
    """Test main workflow with new version detected."""
    mock_tracker = Mock()
    mock_tracker.is_new_version.return_value = True
    mock_tracker_class.return_value = mock_tracker

    mock_fetch.return_value = {
        'version': '10.1.50',
        'filename': 'apache-tomcat-10.1.50.tar.gz',
        'download_url': 'https://example.com/file.tar.gz',
        'sha512_url': 'https://example.com/file.tar.gz.sha512'
    }

    mock_download.return_value = True

    main()

    assert mock_download.called
    mock_tracker.add_version.assert_called_with('10.1.50')
    assert mock_notify.called


@patch('main.fetch_latest_tomcat_version')
@patch('main.VersionTracker')
def test_main_already_downloaded(mock_tracker_class, mock_fetch):
    """Test main workflow with already downloaded version."""
    mock_tracker = Mock()
    mock_tracker.is_new_version.return_value = False
    mock_tracker_class.return_value = mock_tracker

    mock_fetch.return_value = {
        'version': '10.1.50',
        'filename': 'apache-tomcat-10.1.50.tar.gz',
        'download_url': 'https://example.com/file.tar.gz',
        'sha512_url': 'https://example.com/file.tar.gz.sha512'
    }

    main()

    mock_tracker.add_version.assert_not_called()


@patch('main.download_file')
@patch('main.fetch_latest_tomcat_version')
@patch('main.VersionTracker')
def test_main_download_failure(mock_tracker_class, mock_fetch, mock_download):
    """Test main workflow with download failure."""
    mock_tracker = Mock()
    mock_tracker.is_new_version.return_value = True
    mock_tracker_class.return_value = mock_tracker

    mock_fetch.return_value = {
        'version': '10.1.50',
        'filename': 'apache-tomcat-10.1.50.tar.gz',
        'download_url': 'https://example.com/file.tar.gz',
        'sha512_url': 'https://example.com/file.tar.gz.sha512'
    }

    mock_download.return_value = False

    main()

    mock_tracker.add_version.assert_not_called()


@patch('main.fetch_latest_tomcat_version')
@patch('main.VersionTracker')
def test_main_fetch_failure(mock_tracker_class, mock_fetch):
    """Test main workflow with fetch failure."""
    mock_tracker = Mock()
    mock_tracker_class.return_value = mock_tracker

    mock_fetch.return_value = None

    main()

    mock_tracker.is_new_version.assert_not_called()


@patch('main.send_mattermost_notification')
@patch('main.download_file')
@patch('main.fetch_all_tomcat_versions')
@patch('main.VersionTracker')
def test_main_download_all_mode(mock_tracker_class, mock_fetch_all, mock_download, mock_notify):
    """Test main workflow with --all flag."""
    mock_tracker = Mock()
    # Need enough return values for all major versions * versions per major version
    mock_tracker.is_new_version.side_effect = [True, False] * 3
    mock_tracker_class.return_value = mock_tracker

    mock_fetch_all.return_value = [
        {
            'version': '10.1.49',
            'filename': 'apache-tomcat-10.1.49.tar.gz',
            'download_url': 'https://example.com/10.1.49.tar.gz',
            'sha512_url': 'https://example.com/10.1.49.tar.gz.sha512'
        },
        {
            'version': '10.1.50',
            'filename': 'apache-tomcat-10.1.50.tar.gz',
            'download_url': 'https://example.com/10.1.50.tar.gz',
            'sha512_url': 'https://example.com/10.1.50.tar.gz.sha512'
        }
    ]

    mock_download.return_value = True

    main(download_all=True)

    # Should download new versions across all major versions
    assert mock_download.call_count >= 1


@patch('main.fetch_all_tomcat_versions')
@patch('main.VersionTracker')
def test_main_download_all_no_versions(mock_tracker_class, mock_fetch_all):
    """Test main with --all when no versions found."""
    mock_tracker = Mock()
    mock_tracker_class.return_value = mock_tracker

    mock_fetch_all.return_value = []

    main(download_all=True)

    mock_tracker.is_new_version.assert_not_called()


@patch('main.verify_sha512')
@patch('main.DOWNLOAD_DIR')
def test_verify_mode_success(mock_download_dir, mock_verify):
    """Test verify mode with successful verification."""
    mock_tar_file = Mock(spec=Path)
    mock_tar_file.name = "apache-tomcat-10.1.50.tar.gz"

    mock_sha512_file = Mock(spec=Path)
    mock_sha512_file.exists.return_value = True

    mock_download_dir.exists.return_value = True
    mock_download_dir.glob.return_value = [mock_tar_file]

    with patch('main.Path') as mock_path_class:
        mock_path_class.return_value = mock_sha512_file
        mock_verify.return_value = True
        verify_mode()

    assert mock_verify.called


@patch('main.DOWNLOAD_DIR')
def test_verify_mode_no_directory(mock_download_dir):
    """Test verify mode when download directory doesn't exist."""
    mock_download_dir.exists.return_value = False

    verify_mode()


@patch('main.DOWNLOAD_DIR')
def test_verify_mode_no_files(mock_download_dir):
    """Test verify mode when no files found."""
    mock_download_dir.exists.return_value = True
    mock_download_dir.glob.return_value = []

    verify_mode()


@patch('main.verify_sha512')
@patch('main.DOWNLOAD_DIR')
def test_verify_mode_missing_sha512(mock_download_dir, mock_verify):
    """Test verify mode when SHA512 file is missing."""
    mock_tar_file = Mock(spec=Path)
    mock_tar_file.name = "apache-tomcat-10.1.50.tar.gz"

    mock_sha512_file = Mock(spec=Path)
    mock_sha512_file.exists.return_value = False

    mock_download_dir.exists.return_value = True
    mock_download_dir.glob.return_value = [mock_tar_file]

    with patch('main.Path') as mock_path_class:
        mock_path_class.return_value = mock_sha512_file
        verify_mode()

    mock_verify.assert_not_called()


@patch('main.verify_sha512')
@patch('main.DOWNLOAD_DIR')
def test_verify_mode_verification_failed(mock_download_dir, mock_verify):
    """Test verify mode when verification fails."""
    mock_tar_file = Mock(spec=Path)
    mock_tar_file.name = "apache-tomcat-10.1.50.tar.gz"

    mock_sha512_file = Mock(spec=Path)
    mock_sha512_file.exists.return_value = True

    mock_download_dir.exists.return_value = True
    mock_download_dir.glob.return_value = [mock_tar_file]

    with patch('main.Path') as mock_path_class:
        mock_path_class.return_value = mock_sha512_file
        mock_verify.return_value = False
        verify_mode()

    assert mock_verify.called
