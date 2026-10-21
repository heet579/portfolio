"""Small CLI and import surface for the CUAD dataset."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.ingestion.loader import DEFAULT_DATASET, Contract, load_contracts

__all__ = ["Contract", "load_contracts"]


def print_stats(contracts: list[Contract]) -> None:
    categories = {category for contract in contracts for category in contract.clause_categories}
    print(f"Contracts: {len(contracts)}")
    print(f"Clause categories: {len(categories)}")
    print(f"Contract text characters: {sum(len(contract.text) for contract in contracts):,}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect and access the CUAD dataset")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("stats", help="show dataset statistics")
    list_parser = subcommands.add_parser("list", help="list contract titles")
    list_parser.add_argument("--limit", type=int, default=10)
    show_parser = subcommands.add_parser("show", help="print one contract")
    show_parser.add_argument("index", type=int, help="1-based contract index")
    search_parser = subcommands.add_parser("search", help="search contract text")
    search_parser.add_argument("query")
    search_parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    contracts = load_contracts(args.dataset)

    if args.command == "stats":
        print_stats(contracts)
    elif args.command == "list":
        for contract in contracts[: args.limit]:
            print(f"{contract.index:04d}  {contract.title}")
    elif args.command == "show":
        if args.index < 1 or args.index > len(contracts):
            raise SystemExit(f"index must be between 1 and {len(contracts)}")
        contract = contracts[args.index - 1]
        print(f"{contract.title}\n{'=' * len(contract.title)}\n{contract.text}")
    elif args.command == "search":
        query = args.query.casefold()
        matches = [contract for contract in contracts if query in contract.text.casefold()]
        for contract in matches[: args.limit]:
            print(f"{contract.index:04d}  {contract.title}")
        print(f"Matches: {len(matches)}")


if __name__ == "__main__":
    main()
