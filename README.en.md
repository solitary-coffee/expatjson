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
No dependencies. Prebuilt wheels include a C++ extension.

[日本語](https://github.com/solitary-coffee/expatjson/blob/main/README.md) | English

**Documentation:** <https://solitary-coffee.github.io/expatjson/en/>

## Installation

```bash
pip install expatjson
```

Python 3.9 or later. Wheels are provided for Windows, Linux and macOS on x86-64 and ARM64.

## Usage

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>Coffee</title><tag>a</tag><tag>b</tag></book>')
print(doc)
# {'book': {'@id': '1', 'title': 'Coffee', 'tag': ['a', 'b']}}

print(expatjson.to_json('<a><b>1</b></a>'))
# {"a":{"b":"1"}}
```

A single element gives a value, repeated elements give a list. Use `expatjson.as_list` to handle both.

## Documentation

| Page | Contents |
|---|---|
| [Installation](https://solitary-coffee.github.io/expatjson/en/install/) | supported platforms, building the C++ extension |
| [Usage](https://solitary-coffee.github.io/expatjson/en/usage/) | files, gzip, choosing the parser, command line |
| [Conversion rules](https://solitary-coffee.github.io/expatjson/en/conversion/) | how XML maps to the result, single value or list |
| [Error handling](https://solitary-coffee.github.io/expatjson/en/errors/) | exception hierarchy, error codes |
| [API reference](https://solitary-coffee.github.io/expatjson/en/api/) | functions, arguments, environment variables |

## Contact

[Issues](https://github.com/solitary-coffee/expatjson/issues) or <kikukazu.kk0226@gmail.com>. Report vulnerabilities as described in [SECURITY](https://github.com/solitary-coffee/expatjson/blob/main/SECURITY.md).

## License

[MIT License](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE) © 孤独のコーヒー

Bundles [Expat](https://libexpat.github.io/) (MIT License, `third_party/expat/COPYING`).
