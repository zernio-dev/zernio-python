"""
Basic usage example for Zernio Python SDK.

This example demonstrates:
- Initializing the client
- Listing profiles and accounts
- Listing scheduled posts
"""

import os

from zernio import Zernio


def main() -> None:
    # Initialize client
    api_key = os.getenv("ZERNIO_API_KEY") or os.getenv("LATE_API_KEY")
    if not api_key:
        print("Set ZERNIO_API_KEY environment variable")
        return

    client = Zernio(api_key=api_key)

    # List profiles
    print("=== Profiles ===")
    profiles = client.v2.profiles.list_profiles()
    for profile in profiles.get("data", []):
        print(f"  - {profile['name']} (ID: {profile['id']})")

    # List connected accounts
    print("\n=== Connected Accounts ===")
    accounts = client.v2.accounts.list_accounts()
    for account in accounts.get("data", []):
        print(f"  - {account['platform']}: {account.get('username', 'N/A')}")

    # List scheduled posts
    print("\n=== Scheduled Posts ===")
    posts = client.v2.posts.list_posts(query={"status": "scheduled", "limit": 5})
    for post in posts.get("data", []):
        print(f"  - {(post['content'] or '')[:50]}... ({post['status']})")

    # See publish_post.py for scheduling a post with a connected X account.


if __name__ == "__main__":
    main()
