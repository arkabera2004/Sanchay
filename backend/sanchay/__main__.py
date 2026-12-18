"""CLI entry point: `python -m sanchay seed|run|import|benchmark`."""

import sys


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("usage: python -m sanchay <seed|run|import|benchmark> [options]")
        sys.exit(1)

    command = args[0]
    if command == "seed":
        from sanchay.seed import seed

        seed()
    elif command == "run":
        from sanchay.orchestrator import run_daily, run_weekly

        if "--daily" in args:
            run_daily()
        else:
            run_weekly()
    elif command == "import":
        import json

        from sanchay.importer import import_directory

        if "--dir" not in args:
            print("usage: python -m sanchay import --dir <folder>")
            sys.exit(1)
        data_dir = args[args.index("--dir") + 1]
        report = import_directory(data_dir)
        print(json.dumps(report, indent=2))
    elif command == "benchmark":
        from sanchay.benchmark import run_carparts_benchmark

        if len(args) < 2 or args[1] != "carparts":
            print("usage: python -m sanchay benchmark carparts")
            sys.exit(1)
        run_carparts_benchmark()
    else:
        print(f"unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
