import requests
import hashlib
from pathlib import Path
from config import PROXIES


def download_file(url: str, download_dir: Path, filename: str, sha512_url: str = None) -> bool:
    """
    Download a file from URL to the specified directory.
    Optionally downloads and verifies SHA512 checksum.

    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure download directory exists
        download_dir.mkdir(parents=True, exist_ok=True)

        file_path = download_dir / filename

        # Download main file
        print(f"Downloading {filename}...")
        response = requests.get(url, stream=True, timeout=300, proxies=PROXIES)
        response.raise_for_status()

        # Write file in chunks
        with open(file_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        print(f"Downloaded to {file_path}")

        # Download and verify SHA512 if URL provided
        if sha512_url:
            sha512_filename = filename + '.sha512'
            sha512_path = download_dir / sha512_filename

            print(f"Downloading {sha512_filename}...")
            response = requests.get(sha512_url, timeout=30, proxies=PROXIES)
            response.raise_for_status()

            sha512_path.write_text(response.text)
            print(f"Downloaded {sha512_filename}")

            # Verify checksum
            if verify_sha512(file_path, sha512_path):
                print(f"✓ SHA512 verification successful")
            else:
                print(f"✗ SHA512 verification failed!")
                return False

        return True

    except Exception as e:
        print(f"Error downloading file: {e}")
        return False


def verify_sha512(file_path: Path, sha512_path: Path) -> bool:
    """
    Verify file SHA512 checksum.

    Returns:
        True if checksum matches, False otherwise
    """
    try:
        # Read expected checksum from .sha512 file
        sha512_content = sha512_path.read_text().strip()
        # Format is usually: "checksum *filename" or just "checksum"
        expected_checksum = sha512_content.split()[0]

        # Calculate actual checksum
        sha512_hash = hashlib.sha512()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha512_hash.update(chunk)
        actual_checksum = sha512_hash.hexdigest()

        return actual_checksum.lower() == expected_checksum.lower()

    except Exception as e:
        print(f"Error verifying SHA512: {e}")
        return False
