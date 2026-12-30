"""Print an order's rows and its exact message-ID matches in a text log."""
import argparse
from pathlib import Path

from incident import view


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", help="Value of the order= field, for example O-42")
    parser.add_argument("log", type=Path, help="UTF-8 log with whitespace-delimited key=value fields")
    args = parser.parse_args()
    try:
        lines = args.log.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    for line in view(lines, args.order, "linked"):
        print(line)


if __name__ == "__main__":
    main()
