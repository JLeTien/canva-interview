"""CLI entry point: python -m boot_solver --config <path> --input '<json>'"""

import argparse
import json
import sys

from boot_solver import can_fit, configure


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m boot_solver",
        description="Check whether luggage fits in each car boot defined in the config.",
    )
    parser.add_argument(
        "--config",
        default=None,
        metavar="PATH",
        help="Path to the JSON dimensions file (default: data/dimensions.json).",
    )
    parser.add_argument(
        "--input",
        required=True,
        metavar="JSON",
        help='Luggage input as a JSON object, e.g. \'{"large_suitcase": 2}\'.',
    )
    return parser


def main() -> int:
    """Parse arguments, run the solver, and print results. Returns an exit code."""
    parser = _build_parser()
    args = parser.parse_args()

    if args.config:
        configure(args.config)

    try:
        luggage_input: dict[str, int] = json.loads(args.input)
    except json.JSONDecodeError as exc:
        print(f"Error: --input is not valid JSON: {exc}", file=sys.stderr)
        return 2

    if not isinstance(luggage_input, dict):
        print("Error: --input must be a JSON object, e.g. '{\"large_suitcase\": 2}'", file=sys.stderr)
        return 2

    try:
        results = can_fit(luggage_input)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    # Align the car names for readable output.
    width = max(len(name) for name in results) if results else 0
    for car, fits in results.items():
        status = "fits" if fits else "does not fit"
        print(f"  {car:<{width}}  {'✓' if fits else '✗'}  {status}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
