import argparse
from pathlib import Path
from config import TOMCAT_VERSIONS, TOMCAT_BASE_URL, MATTERMOST_WEBHOOK_URL, DOWNLOAD_DIR, TRACKER_FILE
from fetcher import fetch_latest_tomcat_version, fetch_all_tomcat_versions
from tracker import VersionTracker
from downloader import download_file, verify_sha512
from notifier import send_mattermost_notification


def verify_mode():
    """Verify integrity of already downloaded files."""
    print("Verifying downloaded Tomcat files...\n")

    if not DOWNLOAD_DIR.exists():
        print(f"Download directory {DOWNLOAD_DIR} does not exist.")
        return

    # Find all .tar.gz files
    tar_files = list(DOWNLOAD_DIR.glob("apache-tomcat-*.tar.gz"))

    if not tar_files:
        print(f"No Tomcat files found in {DOWNLOAD_DIR}")
        return

    verified = 0
    failed = 0

    for tar_file in sorted(tar_files):
        sha512_file = Path(str(tar_file) + '.sha512')

        if not sha512_file.exists():
            print(f"✗ {tar_file.name}: SHA512 file not found")
            failed += 1
            continue

        print(f"Verifying {tar_file.name}...")
        if verify_sha512(tar_file, sha512_file):
            print(f"✓ {tar_file.name}: SHA512 verification successful")
            verified += 1
        else:
            print(f"✗ {tar_file.name}: SHA512 verification FAILED!")
            failed += 1

    print(f"\n{verified} files verified successfully, {failed} failed.")


def main(download_all=False):
    """Main workflow to check and download new Tomcat versions."""
    if download_all:
        print("Fetching ALL Apache Tomcat versions...")
    else:
        print("Checking for new Apache Tomcat versions...")

    tracker = VersionTracker(TRACKER_FILE)

    # Check each Tomcat major version
    for major_version in TOMCAT_VERSIONS:
        url = TOMCAT_BASE_URL.format(version=major_version)
        print(f"\nChecking Tomcat {major_version}...")

        # Fetch version info (all or just latest)
        if download_all:
            versions = fetch_all_tomcat_versions(url)
            if not versions:
                print(f"Could not fetch Tomcat {major_version} information.")
                continue
            print(f"Found {len(versions)} version(s) for Tomcat {major_version}")
        else:
            latest = fetch_latest_tomcat_version(url)
            if not latest:
                print(f"Could not fetch Tomcat {major_version} information.")
                continue
            versions = [latest]
            print(f"Latest Tomcat {major_version} version: {latest['version']}")

        # Process each version
        for version_info in versions:
            version = version_info['version']
            filename = version_info['filename']
            download_url = version_info['download_url']
            sha512_url = version_info['sha512_url']

            # Check if this version is new
            if not tracker.is_new_version(version):
                if download_all:
                    print(f"  {version}: already downloaded")
                continue

            print(f"New version detected: {version}")

            # Download the file with SHA512 verification
            success = download_file(download_url, DOWNLOAD_DIR, filename, sha512_url)
            if not success:
                print(f"Download or verification failed for {version}.")
                continue

            # Update tracker
            tracker.add_version(version)

            # Send notification
            send_mattermost_notification(MATTERMOST_WEBHOOK_URL, version, filename, download_url)

    print("\nDone!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tomcat version fetcher and verifier")
    parser.add_argument("--verify", action="store_true", help="Verify already downloaded files")
    parser.add_argument("--all", action="store_true", help="Download all available versions, not just the latest")
    args = parser.parse_args()

    if args.verify:
        verify_mode()
    else:
        main(download_all=args.all)
