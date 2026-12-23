"""Command-line interface for OMERTA."""

from __future__ import annotations

import argparse
import sys

from .engine import InvestigationError, build_pivot_chain, export_json, investigate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect passive public-source OSINT leads.")
    parser.add_argument("identifier", help="Username, email, phone, domain, or IP address")
    parser.add_argument(
        "--type",
        choices=("username", "email", "phone", "domain", "ip_address"),
        default="username",
        help="Identifier type (default: username)",
    )
    parser.add_argument("--pivots", action="store_true", help="Include a pivot list from observed findings")
    args = parser.parse_args(argv)

    try:
        results = investigate(args.identifier, args.type)
    except InvestigationError as error:
        print(f"OMERTA: {error}", file=sys.stderr)
        return 2

    if args.pivots:
        results["pivot_chain"] = build_pivot_chain(args.identifier, results["findings"])
    print(export_json(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
