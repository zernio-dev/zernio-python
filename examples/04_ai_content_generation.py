"""
AI Content Generation example. Install with pip install "zernio-sdk[ai]" for OpenAI.

This example demonstrates:
- Using the ContentGenerator with OpenAI
- Generating platform-specific content
- Combining AI generation with Zernio scheduling
"""

import asyncio
import os

from zernio import Zernio
from late.ai import ContentGenerator, GenerateRequest


async def main() -> None:
    zernio_key = os.getenv("ZERNIO_API_KEY") or os.getenv("LATE_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    if not zernio_key:
        print("Set ZERNIO_API_KEY environment variable")
        return

    if not openai_key:
        print("Set OPENAI_API_KEY for AI generation")
        print("(Showing Zernio-only examples instead)\n")

    client = Zernio(api_key=zernio_key)

    # If OpenAI key is available, generate content
    if openai_key:
        generator = ContentGenerator(provider="openai", api_key=openai_key)

        print("=== Generating Content ===")

        # Generate for different platforms
        platforms = ["twitter", "linkedin", "instagram"]
        topic = "the benefits of automation for social media managers"

        for platform in platforms:
            request = GenerateRequest(
                prompt=f"Write about {topic}",
                platform=platform,
                tone="professional",
                max_tokens=300,
            )

            response = await generator.agenerate(request)
            print(f"\n--- {platform.upper()} ---")
            print(response.text[:200] + "..." if len(response.text) > 200 else response.text)

        # Using convenience method
        print("\n=== Quick Generation ===")
        post = generator.generate_post(
            topic="productivity tips for remote workers",
            platform="twitter",
            tone="casual",
        )
        print(f"Twitter post: {post}")

    # Show how to combine with Zernio
    print("\n=== Available Accounts ===")
    accounts = client.v2.accounts.list_accounts()
    for acc in accounts.get("data", []):
        print(f"  - {acc['platform']}: {acc.get('username', 'N/A')}")

    print("\n(Combine AI generation with client.v2.posts.create_post(body=...) to schedule)")


if __name__ == "__main__":
    asyncio.run(main())
