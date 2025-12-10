import pytest
import os
from unittest.mock import patch


def test_config_tomcat_versions():
    """Test TOMCAT_VERSIONS configuration."""
    from config import TOMCAT_VERSIONS

    assert isinstance(TOMCAT_VERSIONS, list)
    assert len(TOMCAT_VERSIONS) > 0
    assert all(isinstance(v, int) for v in TOMCAT_VERSIONS)


def test_config_tomcat_base_url():
    """Test TOMCAT_BASE_URL configuration."""
    from config import TOMCAT_BASE_URL

    assert isinstance(TOMCAT_BASE_URL, str)
    assert "{version}" in TOMCAT_BASE_URL
    assert TOMCAT_BASE_URL.startswith("https://")


def test_config_download_dir():
    """Test DOWNLOAD_DIR configuration."""
    from config import DOWNLOAD_DIR

    assert DOWNLOAD_DIR is not None


def test_config_tracker_file():
    """Test TRACKER_FILE configuration."""
    from config import TRACKER_FILE

    assert TRACKER_FILE is not None
    assert str(TRACKER_FILE).endswith('.json')


@patch.dict(os.environ, {'HTTP_PROXY': 'http://proxy.example.com:8080'})
def test_config_http_proxy_set():
    """Test PROXIES when HTTP_PROXY is set."""
    # Need to reload config module to pick up new env var
    import importlib
    import config
    importlib.reload(config)

    assert 'http' in config.PROXIES
    assert config.PROXIES['http'] == 'http://proxy.example.com:8080'


@patch.dict(os.environ, {'HTTPS_PROXY': 'http://proxy.example.com:8080'})
def test_config_https_proxy_set():
    """Test PROXIES when HTTPS_PROXY is set."""
    import importlib
    import config
    importlib.reload(config)

    assert 'https' in config.PROXIES
    assert config.PROXIES['https'] == 'http://proxy.example.com:8080'


@patch.dict(os.environ, {}, clear=True)
def test_config_no_proxy():
    """Test PROXIES when no proxy environment variables are set."""
    import importlib
    import config
    importlib.reload(config)

    # PROXIES should be empty or not contain proxy keys
    assert 'http' not in config.PROXIES or config.PROXIES.get('http') is None
    assert 'https' not in config.PROXIES or config.PROXIES.get('https') is None
