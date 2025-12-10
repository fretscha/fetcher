import requests
from config import PROXIES


def send_mattermost_notification(webhook_url: str, version: str, filename: str, download_url: str) -> bool:
    """
    Send notification to Mattermost about new Tomcat version.

    Returns:
        True if successful, False otherwise
    """
    if not webhook_url:
        print("No Mattermost webhook URL configured. Skipping notification.")
        return False

    try:
        message = {
            "text": f"### New Apache Tomcat Version Available\n\n"
                   f"**Version:** {version}\n"
                   f"**Filename:** {filename}\n"
                   f"**Download URL:** {download_url}\n\n"
                   f"The file has been downloaded successfully."
        }

        response = requests.post(webhook_url, json=message, timeout=10, proxies=PROXIES)
        response.raise_for_status()

        print(f"Notification sent to Mattermost for version {version}")
        return True

    except Exception as e:
        print(f"Error sending Mattermost notification: {e}")
        return False
