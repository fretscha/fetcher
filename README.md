# Tomcat Version Fetcher

Automatically checks for new Apache Tomcat releases (versions 9, 10, and 11), downloads them, and sends notifications to Mattermost.

## Setup

1. Install dependencies:
```bash
uv sync
```

2. Configure environment variables:

   **Option A: Using .env file (recommended)**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

   **Option B: Export environment variables**
   ```bash
   export MATTERMOST_WEBHOOK_URL="https://your-mattermost-server.com/hooks/xxx"
   export DOWNLOAD_DIR="/path/to/downloads"  # Optional, defaults to ./downloads
   export HTTP_PROXY="http://proxy.example.com:8080"  # Optional
   export HTTPS_PROXY="http://proxy.example.com:8080"  # Optional
   ```

## Usage

**Check for new versions and download (latest only):**
```bash
python main.py
```

**Download all available versions:**
```bash
python main.py --all
```

This will download all available versions for each Tomcat major version (9, 10, 11), not just the latest.

**Verify already downloaded files:**
```bash
python main.py --verify
```

This will check the SHA512 integrity of all downloaded Tomcat files without fetching new versions.

## Cron Setup

To run every day at 9 AM:
```bash
crontab -e
```

Add:
```
0 9 * * * cd /Users/fts/projects/fetcher && source .venv/bin/activate && MATTERMOST_WEBHOOK_URL="your-webhook-url" python main.py
```

## How It Works

1. Checks Tomcat versions 9, 10, and 11 from https://dlcdn.apache.org/tomcat/
2. For each version, fetches the latest release
3. Checks if it's already downloaded (using `tomcat_versions.json` tracker)
4. If new:
   - Downloads the tar.gz file
   - Downloads the .sha512 checksum file
   - Verifies the download integrity using SHA512
   - Sends Mattermost notification
5. If already downloaded: skips to next version

## Configuration

### Tomcat Versions
To monitor different Tomcat versions, edit `TOMCAT_VERSIONS` in [config.py](config.py):
```python
TOMCAT_VERSIONS = [9, 10, 11]  # Add or remove versions as needed
```

### Proxy Support
The application supports HTTP/HTTPS proxies via environment variables:
- `HTTP_PROXY` - Proxy for HTTP requests
- `HTTPS_PROXY` - Proxy for HTTPS requests

These can be set in the `.env` file or as environment variables.

## Testing

Run tests with coverage:
```bash
pytest tests/ --cov=. --cov-report=term-missing
```

Current test coverage: **99%**

Run all tests:
```bash
pytest tests/ -v
```

Test suite includes:
- 49 tests covering all modules
- Unit tests for all major functionality
- Mock-based tests for external dependencies
- CLI argument parsing tests
- Error handling and edge case tests
