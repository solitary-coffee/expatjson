# expatjson

[![PyPI](https://img.shields.io/pypi/v/expatjson.svg?cacheSeconds=3600&v=1.0.0)](https://pypi.org/project/expatjson/)
[![Downloads](https://img.shields.io/pypi/dm/expatjson?cacheSeconds=3600&v=1.0.0)](https://pypistats.org/packages/expatjson)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](https://pypi.org/project/expatjson/#files)
[![OS](https://img.shields.io/badge/os-Windows%20%7C%20Linux%20%7C%20macOS-555555)](https://pypi.org/project/expatjson/#files)
[![Arch](https://img.shields.io/badge/arch-x86--64%20%7C%20ARM64-555555)](https://pypi.org/project/expatjson/#files)
[![Wheel](https://img.shields.io/pypi/wheel/expatjson.svg?cacheSeconds=3600&v=1.0.0)](https://pypi.org/project/expatjson/#files)
[![CI](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml/badge.svg)](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE)

Convert XML to a Python `dict` or to JSON. Parsing is done by Expat.
No dependencies. Prebuilt wheels include a C++ extension, so you do not need a compiler.


```bash
pip install expatjson
```

## Features

- Uses the C++ extension when available, otherwise a pure Python implementation.
- Needs only the standard library.
- Rejects DTDs and entity declarations, and limits input size and nesting depth.
- Errors carry a line, column and error code, with messages in Japanese (default) or English.
- Attributes become `@name`, text becomes `#text`, repeated elements become lists.

## Quick start

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>Coffee</title><tag>a</tag><tag>b</tag></book>')
print(doc)
# {'book': {'@id': '1', 'title': 'Coffee', 'tag': ['a', 'b']}}

print(expatjson.to_json('<a><b>1</b></a>'))
# {"a":{"b":"1"}}
```

## Performance

Measured on Windows 10, Python 3.11 (generated documents, median of 7 runs). Results depend on documents and
platform; run `python bench/bench.py`.

| Parser | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## Next

- [Installation](install.md)
- [Usage](usage.md)
- [Error handling](errors.md)
- [API reference](api.md)
