"""Preview a staggered cross-posting schedule without creating posts.

Use API v2 to list connected accounts and the legacy PlatformConfig to plan
the delays. See publish_post.py for a working v2 scheduling example.
"""

import asyncio
import os

from zernio import Zernio
from late.pipelines import PlatformConfig


async def main() -> None:
    api_key = os.getenv("ZERNIO_API_KEY") or os.getenv("LATE_API_KEY")
    if not api_key:
        print("Set ZERNIO_API_KEY environment variable")
        return

    client = Zernio(api_key=api_key)

    # Get available accounts
    accounts = await client.v2.accounts.alist_accounts(query={"status": "connected"})
    account_list = [a for a in accounts["data"] if not a["needsReconnection"]]

    if len(account_list) < 2:
        print("Need at least 2 connected accounts for cross-posting")
        return

    # Build platform configs from available accounts
    platforms = [
        PlatformConfig(
            platform=acc["platform"],
            account_id=acc["id"],
            delay_minutes=i * 5,  # 5 minutes apart
        )
        for i, acc in enumerate(account_list[:3])
    ]

    print(f"Preview for {len(platforms)} accounts:")
    for p in platforms:
        print(f"  - {p.platform} (delay: {p.delay_minutes}min)")


if __name__ == "__main__":
    asyncio.run(main())
