"""Command line: ``python -m expatjson input.xml [-o output.json] [--indent 2] [--lang ja]``."""
from __future__ import annotations

import argparse
import json
import sys

from . import ExpatJsonError, __version__, backend, parse, parse_file, set_language, DEFAULT_MAX_SIZE


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(prog="expatjson", description="Convert XML to JSON.")
    parser.add_argument("input", help="XML file, or '-' for standard input")
    parser.add_argument("-o", "--output", help="output file (default: standard output)")
    parser.add_argument("--indent", type=int)
    parser.add_argument("--max-size", type=int, default=DEFAULT_MAX_SIZE)
    parser.add_argument("--lang", choices=("en", "ja"))
    parser.add_argument("--version", action="version", version=f"expatjson {__version__} ({backend()})")
    args = parser.parse_args(argv)
    if args.lang:
        set_language(args.lang)
    try:
        if args.input == "-":
            document = parse(sys.stdin.buffer.read(args.max_size + 1), max_size=args.max_size)
        else:
            document = parse_file(args.input, max_size=args.max_size)
    except ExpatJsonError as error:
        print(f"expatjson: {error}\n  {error.hint()}", file=sys.stderr)
        return 1
    text = json.dumps(document, ensure_ascii=False, indent=args.indent)
    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
    else:
        sys.stdout.buffer.write((text + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
