"""Compare parsing time on generated documents: native, pure Python and (if installed) xmltodict.

    python bench/bench.py
"""
import platform
import statistics
import timeit
from importlib.metadata import version

import expatjson


def document(entries: int) -> bytes:
    body = "".join(
        f'<entry id="{i}" lang="ja"><title>項目 {i}</title><value unit="mm">{i % 97}</value>'
        f"<tags><tag>a</tag><tag>b</tag></tags><note> text &amp; more </note></entry>"
        for i in range(entries))
    return f"<?xml version='1.0' encoding='UTF-8'?><feed>{body}</feed>".encode()


def main() -> None:
    parsers = {}
    if expatjson.backend() == "native":
        parsers["expatjson (native)"] = lambda d: expatjson.parse(d, backend="native")
    parsers["expatjson (python)"] = lambda d: expatjson.parse(d, backend="python")
    try:
        import xmltodict
        parsers[f"xmltodict {version('xmltodict')}"] = xmltodict.parse
    except ImportError:
        pass
    print(f"Python {platform.python_version()} / {platform.system()} {platform.machine()}")
    for entries in (10, 1000, 20000):
        data = document(entries)
        number = max(1, 20000 // entries)
        expected = None
        print(f"\n{len(data) / 1024:.1f} KiB ({entries} entries), median of 7 runs")
        for name, parse in parsers.items():
            result = parse(data)
            if expected is None:
                expected = result
            assert result == expected, name
            runs = timeit.repeat(lambda: parse(data), number=number, repeat=7)
            print(f"  {name:24s} {statistics.median(runs) / number * 1000:9.3f} ms")


if __name__ == "__main__":
    main()
