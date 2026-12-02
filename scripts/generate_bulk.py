"""Run from the project root: python -m scripts.generate_bulk --count 1000."""

import argparse
import json
from pathlib import Path

from data import historical_transactions

DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "data" / "payments_bulk.json"


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic historical data.")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be at least 1.")
    if args.output.exists() and not args.overwrite:
        parser.error(
            "The output already exists. Choose --output or use --overwrite "
            "only when you intend to replace the historical data."
        )

    rows = historical_transactions(args.count, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if args.overwrite else "x"
    with args.output.open(mode, encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"Generated {len(rows)} rows in {args.output}")


if __name__ == "__main__":
    main()
