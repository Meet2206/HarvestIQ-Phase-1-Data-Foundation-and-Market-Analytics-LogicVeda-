#!/usr/bin/env python3
"""HarvestIQ load entry point; validation runs on every invocation."""

from validate_transactions import main


if __name__ == "__main__":
    raise SystemExit(main())
