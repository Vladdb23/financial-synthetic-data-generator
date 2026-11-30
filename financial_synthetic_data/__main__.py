"""Command line entry point."""
import argparse
from datetime import date
from pathlib import Path

from .export import export
from .generator import generate


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate fictional EUR transactions.")
    parser.add_argument("output", type=Path, help="destination .csv or .xlsx file")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2025, 1, 1))
    parser.add_argument("--end", type=date.fromisoformat, default=date(2025, 12, 31))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--locale", choices=("eu", "us"), default="eu")
    parser.add_argument("--imperfect", action="store_true", help="simulate a messy bank export")
    args = parser.parse_args(argv)
    try:
        rows = generate(args.count, args.start, args.end, args.seed)
        export(rows, args.output, args.locale, args.imperfect)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
