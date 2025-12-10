import requests
from bs4 import BeautifulSoup
import re
from typing import Optional, List
from config import PROXIES


def fetch_all_tomcat_versions(url: str) -> List[dict]:
    """
    Fetch all available Tomcat versions from the Apache download page.

    Returns:
        List of dicts with version info, or empty list if error
    """
    try:
        response = requests.get(url, timeout=30, proxies=PROXIES)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all version folders
        version_links = soup.find_all('a', href=re.compile(r'^v\d+\.\d+\.\d+/$'))

        if not version_links:
            return []

        versions = []
        for version_link in version_links:
            version_folder = version_link.get('href')
            version_url = url.rstrip('/') + '/' + version_folder + 'bin/'

            # Fetch the bin directory
            response = requests.get(version_url, timeout=30, proxies=PROXIES)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Find the core tar.gz file
            links = soup.find_all('a', href=re.compile(r'apache-tomcat-.*\.tar\.gz$'))

            core_files = [
                link for link in links
                if 'src' not in link.get('href', '')
                and 'deployer' not in link.get('href', '')
                and 'fulldocs' not in link.get('href', '')
                and 'windows' not in link.get('href', '')
            ]

            if core_files:
                filename = core_files[0].get('href')
                download_url = version_url.rstrip('/') + '/' + filename
                sha512_url = download_url + '.sha512'

                versions.append({
                    'filename': filename,
                    'download_url': download_url,
                    'sha512_url': sha512_url,
                    'version': extract_version(filename)
                })

        return versions

    except Exception as e:
        print(f"Error fetching Tomcat versions: {e}")
        return []


def fetch_latest_tomcat_version(url: str) -> Optional[dict]:
    """
    Fetch the latest Tomcat tar.gz file from the Apache download page.

    Returns:
        dict with 'filename' and 'download_url' or None if not found
    """
    try:
        # First, get the directory listing to find the latest version folder
        response = requests.get(url, timeout=30, proxies=PROXIES)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find all version folders (e.g., v10.1.50/)
        version_links = soup.find_all('a', href=re.compile(r'^v\d+\.\d+\.\d+/$'))

        if not version_links:
            return None

        # Get the latest version folder (last in list)
        latest_version_folder = version_links[-1].get('href')
        version_url = url.rstrip('/') + '/' + latest_version_folder + 'bin/'

        # Now fetch the bin directory to get the tar.gz file
        response = requests.get(version_url, timeout=30, proxies=PROXIES)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Find the core tar.gz file (not src, not deployer, not fulldocs)
        links = soup.find_all('a', href=re.compile(r'apache-tomcat-.*\.tar\.gz$'))

        core_files = [
            link for link in links
            if 'src' not in link.get('href', '')
            and 'deployer' not in link.get('href', '')
            and 'fulldocs' not in link.get('href', '')
            and 'windows' not in link.get('href', '')
        ]

        if not core_files:
            return None

        filename = core_files[0].get('href')
        download_url = version_url.rstrip('/') + '/' + filename
        sha512_url = download_url + '.sha512'

        return {
            'filename': filename,
            'download_url': download_url,
            'sha512_url': sha512_url,
            'version': extract_version(filename)
        }

    except Exception as e:
        print(f"Error fetching Tomcat version: {e}")
        return None


def extract_version(filename: str) -> str:
    """Extract version number from filename."""
    match = re.search(r'apache-tomcat-(\d+\.\d+\.\d+)', filename)
    return match.group(1) if match else filename
