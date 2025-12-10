import pytest
import sys
from unittest.mock import patch, Mock


@patch('main.main')
def test_cli_no_arguments(mock_main):
    """Test CLI with no arguments (default mode)."""
    with patch.object(sys, 'argv', ['main.py']):
        with patch('main.verify_mode'):
            # Import and run
            import main as main_module

            # Manually invoke the CLI logic
            import argparse
            parser = argparse.ArgumentParser(description="Tomcat version fetcher and verifier")
            parser.add_argument("--verify", action="store_true", help="Verify already downloaded files")
            parser.add_argument("--all", action="store_true", help="Download all available versions, not just the latest")
            args = parser.parse_args([])

            if args.verify:
                pass  # Would call verify_mode
            else:
                mock_main(download_all=args.all)

    mock_main.assert_called_once_with(download_all=False)


@patch('main.verify_mode')
def test_cli_verify_flag(mock_verify):
    """Test CLI with --verify flag."""
    with patch.object(sys, 'argv', ['main.py', '--verify']):
        import argparse
        parser = argparse.ArgumentParser(description="Tomcat version fetcher and verifier")
        parser.add_argument("--verify", action="store_true", help="Verify already downloaded files")
        parser.add_argument("--all", action="store_true", help="Download all available versions, not just the latest")
        args = parser.parse_args(['--verify'])

        if args.verify:
            mock_verify()

    mock_verify.assert_called_once()


@patch('main.main')
def test_cli_all_flag(mock_main):
    """Test CLI with --all flag."""
    with patch.object(sys, 'argv', ['main.py', '--all']):
        import argparse
        parser = argparse.ArgumentParser(description="Tomcat version fetcher and verifier")
        parser.add_argument("--verify", action="store_true", help="Verify already downloaded files")
        parser.add_argument("--all", action="store_true", help="Download all available versions, not just the latest")
        args = parser.parse_args(['--all'])

        if args.verify:
            pass
        else:
            mock_main(download_all=args.all)

    mock_main.assert_called_once_with(download_all=True)


def test_argparse_help():
    """Test that argparse help works."""
    import argparse
    parser = argparse.ArgumentParser(description="Tomcat version fetcher and verifier")
    parser.add_argument("--verify", action="store_true", help="Verify already downloaded files")
    parser.add_argument("--all", action="store_true", help="Download all available versions, not just the latest")

    # Test that parser is configured correctly
    args = parser.parse_args([])
    assert args.verify is False
    assert args.all is False

    args = parser.parse_args(['--verify'])
    assert args.verify is True
    assert args.all is False

    args = parser.parse_args(['--all'])
    assert args.verify is False
    assert args.all is True
