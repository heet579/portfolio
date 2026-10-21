import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ingestion.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--extract", action="store_true")
    parser.add_argument("--embed", action="store_true")
    parser.add_argument("--write-neo4j", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    result = run(
        limit=args.limit,
        extract_facts=args.extract,
        embed=args.embed,
        graph=args.write_neo4j,
        dry_run=args.dry_run,
    )
    print(json.dumps(result.__dict__, indent=2))


if __name__ == "__main__":
    main()
