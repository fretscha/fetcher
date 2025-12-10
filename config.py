import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Tomcat versions to monitor
TOMCAT_VERSIONS = [9, 10, 11]

# Tomcat download base URL
TOMCAT_BASE_URL = "https://dlcdn.apache.org/tomcat/tomcat-{version}/"

# Mattermost webhook URL (from environment variable)
MATTERMOST_WEBHOOK_URL = os.getenv("MATTERMOST_WEBHOOK_URL")

# Download directory
DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "./downloads"))

# Tracker file location
TRACKER_FILE = Path("./tomcat_versions.json")

# Proxy configuration (optional)
HTTP_PROXY = os.getenv("HTTP_PROXY")
HTTPS_PROXY = os.getenv("HTTPS_PROXY")

# Build proxies dict for requests library
PROXIES = {}
if HTTP_PROXY:
    PROXIES['http'] = HTTP_PROXY
if HTTPS_PROXY:
    PROXIES['https'] = HTTPS_PROXY
