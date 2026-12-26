"""
Preview a legacy v1 CSV locally. This dry run only checks that the rows parse.
For new imports, use the v2 CSV format with client.v2.posts.validate_post_job
before calling client.v2.posts.create_post_job. The sample file uses v1 columns.

This example demonstrates:
- Using the CSVSchedulerPipeline
- Dry run validation
- Error handling
"""

import os
from pathlib import Path

from late import Late
from late.pipelines import CSVSchedulerPipeline


def main() -> None:
    api_key = os.getenv("LATE_API_KEY") or os.getenv("ZERNIO_API_KEY")
    if not api_key:
        print("Set LATE_API_KEY environment variable")
        return

    client = Late(api_key=api_key)
    pipeline = CSVSchedulerPipeline(client)

    csv_path = Path(__file__).parent / "data" / "sample_posts.csv"

    # Parse the sample without submitting posts or checking account IDs.
    print("=== Dry Run ===")
    results = pipeline.schedule(csv_path, dry_run=True)

    success = sum(1 for r in results if r.success)
    failed = sum(1 for r in results if not r.success)
    print(f"Parsed: {success}, Failed: {failed}")

    for r in results:
        if not r.success:
            print(f"  Row {r.row}: {r.error}")


if __name__ == "__main__":
    main()
