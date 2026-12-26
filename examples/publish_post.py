"""
Example: Publish a post with Zernio SDK.
"""

from datetime import datetime, timedelta, timezone

from zernio import Zernio


def main() -> None:
    client = Zernio()

    # 1. Get your connected accounts
    print("Fetching accounts...")
    accounts_response = client.v2.accounts.list_accounts(
        query={"platform": "twitter", "status": "connected"}
    )
    accounts = [a for a in accounts_response["data"] if not a["needsReconnection"]]

    if not accounts:
        print("No X accounts connected. Connect an account at https://zernio.com")
        return

    print(f"Found {len(accounts)} account(s):")
    for i, acc in enumerate(accounts):
        print(f"  [{i}] {acc['platform']}: {acc.get('username', acc['id'])}")

    # 2. Select first account
    account = accounts[0]
    print(f"\nUsing: {account['platform']} ({account.get('username', '')})")

    # 3. Create post - scheduled for 1 hour from now
    scheduled_time = datetime.now(timezone.utc) + timedelta(hours=1)

    post = client.v2.posts.create_post(body={
        "content": "Hello from the Zernio Python SDK!",
        "platforms": [{"platform": "twitter", "accountId": account["id"]}],
        "scheduledFor": scheduled_time.isoformat(),
    })

    print(f"\n\u2705 Post created!")
    print(f"   ID: {post['id']}")
    print(f"   Status: {post['status']}")
    print(f"   Scheduled: {scheduled_time.strftime('%Y-%m-%d %H:%M')} UTC")


if __name__ == "__main__":
    main()
