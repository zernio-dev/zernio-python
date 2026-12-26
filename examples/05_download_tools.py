"""Check usage with API v2. The old media download tools have been retired."""

from zernio import Zernio


def main() -> None:
    usage = Zernio().v2.usage_and_billing.get_usage()
    print(usage["planName"], usage["billingPeriod"])


if __name__ == "__main__":
    main()
