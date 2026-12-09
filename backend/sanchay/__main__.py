"""CLI entry point: `python -m sanchay seed|run`."""

import sys


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("usage: python -m sanchay <seed|run> [--weekly|--daily]")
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
    else:
        print(f"unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
