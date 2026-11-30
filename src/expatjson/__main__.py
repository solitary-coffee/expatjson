"""コマンド: ``python -m expatjson input.xml [-o output.json] [--indent 2] [--lang en]``."""
from __future__ import annotations

import argparse
import json
import sys

from . import (DEFAULT_MAX_DEPTH, DEFAULT_MAX_SIZE, ExpatJsonError, __version__, backend, parse, parse_file,
               set_language)


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(prog="expatjson", description="XML を JSON に変換します。")
    parser.add_argument("input", help="XML ファイル（'-' は標準入力）")
    parser.add_argument("-o", "--output", help="出力ファイル（省略時は標準出力）")
    parser.add_argument("--indent", type=int, help="インデント幅")
    parser.add_argument("--max-size", type=int, default=DEFAULT_MAX_SIZE, help="入力サイズの上限（バイト）")
    parser.add_argument("--max-depth", type=int, default=DEFAULT_MAX_DEPTH, help="要素の階層の上限")
    parser.add_argument("--backend", choices=("auto", "native", "python"), default="auto",
                        help="使うパーサー（native はネイティブ拡張を必須にする）")
    parser.add_argument("--lang", choices=("ja", "en"), help="エラーメッセージの言語（既定は ja）")
    parser.add_argument("--version", action="version", version=f"expatjson {__version__} ({backend()})")
    args = parser.parse_args(argv)
    if args.lang:
        set_language(args.lang)
    options = {"max_size": args.max_size, "max_depth": args.max_depth, "backend": args.backend}
    try:
        if args.input == "-":
            document = parse(sys.stdin.buffer.read(args.max_size + 1), **options)
        else:
            document = parse_file(args.input, **options)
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
