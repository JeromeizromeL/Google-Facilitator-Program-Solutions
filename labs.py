"""Browse Google Cloud lab notes as plain text, without executing any commands."""

import argparse
import sys
from pathlib import Path


def catalog(root):
    """The original labs are extensionless text files in the repository root."""
    files = sorted(
        (path for path in root.iterdir()
         if not path.name.startswith(".") and not path.suffix
         and not path.is_symlink() and path.is_file()),
        key=lambda path: path.name.casefold(),
    )
    return dict(enumerate(files, start=1))


def select(labs, query):
    if query.isdecimal():
        return labs.get(int(query))
    if not query:
        raise ValueError("Provide a number or title fragment.")
    query = query.casefold()
    matches = [path for path in labs.values() if query in path.name.casefold()]
    if len(matches) > 1:
        raise ValueError("Ambiguous title. Use the number from 'labs.py list'.")
    return matches[0] if matches else None


def search(labs, query, context):
    needle = query.casefold()
    found = False
    for number, path in labs.items():
        lines = path.read_text(encoding="utf-8").splitlines()
        hits = [needle in line.casefold() for line in lines]
        end = 0
        for index, hit in enumerate(hits):
            if not hit:
                continue
            found = True
            start = max(0, index - context)
            if not end:
                print(f"[{number}] {path.name}")
            elif start > end:
                print("  ...")
            # Merge nearby hits without repeating lines or hiding match markers.
            for i in range(max(end, start), min(len(lines), index + context + 1)):
                marker = ">" if hits[i] else " "
                print(f"{marker} {i + 1:4}  {lines[i]}")
            end = index + context + 1
    return found


def main(argv=None, root=Path(__file__).resolve().parent):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="list lab numbers and titles")
    show = commands.add_parser("show", help="print one lab in full")
    show.add_argument("lab", help="number or unique title fragment")
    find = commands.add_parser("search", help="find a literal phrase in all lab notes")
    find.add_argument("phrase")
    find.add_argument("-C", "--context", type=int, default=1,
                      help="lines before and after each match (default 1)")
    args = parser.parse_args(argv)

    try:
        labs = catalog(root)
        if args.action == "list":
            for number, path in labs.items():
                print(f"[{number}] {path.name}")
        elif args.action == "show":
            path = select(labs, args.lab.strip())
            if path is None:
                parser.error("Lab not found. See 'labs.py list'.")
            print(path.read_text(encoding="utf-8"), end="")
        else:
            if not args.phrase.strip() or args.context < 0:
                parser.error("Provide a nonblank phrase and nonnegative context.")
            if not search(labs, args.phrase, args.context):
                print("No matches.", file=sys.stderr)
                return 1
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
