#!/usr/bin/env python3
"""Print the maintained API v2 examples without duplicating them in the generator."""

import sys
from pathlib import Path


def main() -> None:
    if "--print" not in sys.argv:
        print("Use --print to see the README examples")
        return
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
    print(readme[readme.index("## Quick Start"):readme.index("## API v2")].rstrip())


if __name__ == "__main__":
    main()
