# expatjson

[![PyPI](https://img.shields.io/pypi/v/expatjson.svg)](https://pypi.org/project/expatjson/)
[![Python](https://img.shields.io/pypi/pyversions/expatjson.svg)](https://pypi.org/project/expatjson/)
[![Wheel](https://img.shields.io/pypi/wheel/expatjson.svg)](https://pypi.org/project/expatjson/#files)
[![CI](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml/badge.svg)](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE)

**A fast and safe library that converts XML to a Python `dict` or JSON.**
No dependencies. Prebuilt native (C++) wheels, so no compiler is needed.

[日本語](https://github.com/solitary-coffee/expatjson/blob/main/README.md) | English

```bash
pip install expatjson
```

## Contents

- [Features](#features)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Conversion rules](#conversion-rules)
- [Error handling](#error-handling)
- [API reference](#api-reference)
- [Performance](#performance)
- [Contributing](#contributing)
- [Contact](#contact)
- [License](#license)

## Features

- 🚀 **Fast**: the native accelerator is used automatically.
- 📦 **No dependencies**: only the standard library's Expat. The pure Python parser gives the same results.
- 🛡️ **Safe by default**: DTDs and entity declarations are rejected; size and depth are limited.
- 🧭 **Helpful errors**: line, column, error code and a hint, in Japanese (default) or English.
- 🔁 **Familiar shape**: attributes are `@name`, text is `#text`, repeated elements become lists.

## Installation

```bash
pip install expatjson
```

Python 3.9 or later. Prebuilt native wheels are available for:

| OS | CPU | Python |
|---|---|---|
| Windows | x86-64, ARM64 (3.11+) | 3.9 – 3.14 |
| Linux (glibc, musl) | x86-64, ARM64 | 3.9 – 3.14 |
| macOS | Intel, Apple silicon | 3.9 – 3.14 |

```bash
python -c "import expatjson; print(expatjson.backend())"   # "native" = accelerator in use
```

<details>
<summary>It prints <code>python</code> (build the accelerator yourself)</summary>

Other platforms use the pure Python parser. To build the accelerator, install a C++ compiler and reinstall.

| OS | Compiler |
|---|---|
| Windows | [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/), "Desktop development with C++" |
| Debian / Ubuntu | `sudo apt install build-essential python3-dev` |
| Fedora / RHEL | `sudo dnf install gcc-c++ python3-devel` |
| macOS | `xcode-select --install` |

```bash
EXPATJSON_REQUIRE_NATIVE=1 pip install --no-cache-dir --force-reinstall --no-binary expatjson expatjson
```

In PowerShell run `$env:EXPATJSON_REQUIRE_NATIVE="1"` first. With it, the installation fails with the
compiler's message instead of silently falling back.

</details>

<details>
<summary>Install without PyPI</summary>

```bash
pip install git+https://github.com/solitary-coffee/expatjson.git                      # latest source
pip install ./expatjson-<version>-<tags>.whl    # a downloaded wheel
```

</details>

## Quick start

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>Coffee</title><tag>a</tag><tag>b</tag></book>')
print(doc)
# {'book': {'@id': '1', 'title': 'Coffee', 'tag': ['a', 'b']}}

print(expatjson.to_json('<a><b>1</b></a>'))
# {"a":{"b":"1"}}
```

## Usage

```python
doc = expatjson.parse_file("data.xml")
doc = expatjson.parse_gzip(payload)
doc = expatjson.parse_gzip_base64(text)

# raise the limits only for input you trust
doc = expatjson.parse(xml, max_size=50 * 1024 * 1024, max_depth=500)

# one element or many: the same code
for tag in expatjson.as_list(expatjson.get_path(doc, "book", "tag")):
    print(tag)

print(expatjson.to_json(xml, indent=2))
```

```bash
expatjson data.xml --indent 2 -o data.json
cat data.xml | python -m expatjson - --lang en
```

## Conversion rules

| XML | Result |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1"/>` | `{"a": {"@x": "1"}}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

- All values are strings; nothing is converted to numbers or booleans.
- Surrounding whitespace is removed. Comments and processing instructions are ignored.
- Namespace prefixes are kept as written.
- The order between text and child elements is not kept.

## Error handling

Every error is an `ExpatJsonError`, which is also a `ValueError`.

```python
expatjson.set_language("en")
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)            # Mismatched tag at line 2, column ...
    print(error.hint())
    print(error.code)       # mismatched_tag
    print(error.line, error.column, error.byte_offset)
    print(error.to_dict())  # contains no document content
    print(error.snippet)    # short excerpt around the position
```

Messages are Japanese by default; use `set_language("en")`, `EXPATJSON_LANG=en` or `--lang en`.

| Exception | `code` | Cause |
|---|---|---|
| `XMLSyntaxError` | `empty` `syntax` `mismatched_tag` `unclosed` `duplicate_attribute` `undefined_entity` `junk_after_document` `invalid_character` `misplaced_declaration` | Not well-formed |
| `EncodingError` | `encoding` | Unknown or wrong encoding |
| `SizeLimitError` | `size` | Larger than `max_size` (default 20 MiB) |
| `DepthLimitError` | `depth` | Deeper than `max_depth` (default 200) |
| `ForbiddenXMLError` | `forbidden` | DOCTYPE or entity declaration |
| `InputTypeError` (also `TypeError`) | `input_type` | Not `str` or bytes |
| `CompressionError` | `compression` | Broken gzip or Base64 |
| `FileReadError` (also `OSError`) | `file` | The file cannot be read |

The native and Python parsers may use different Expat versions. For unusual malformed input the reported
code or column can differ slightly.

## API reference

| Function | Description |
|---|---|
| `parse(xml, *, max_size, max_depth, backend="auto")` | `str` / `bytes` / `bytearray` / `memoryview` to `dict` |
| `to_json(xml, *, indent=None, ensure_ascii=False, ...)` | to a JSON string |
| `parse_file(path, ...)` | read and convert a file |
| `parse_gzip(data, ...)` | decompress and convert (`max_size` also bounds the output) |
| `parse_gzip_base64(data, ...)` | Base64, then as `parse_gzip` |
| `backend()` | parser used automatically: `"native"` or `"python"` |
| `as_list(value)` | `None` to `[]`, a single value to a one-item list |
| `get_path(doc, *keys, default=None)` | walk nested results safely |
| `set_language("ja" / "en")` | language of error messages |

| Environment variable | Effect |
|---|---|
| `EXPATJSON_BACKEND=python` | do not load the native module |
| `EXPATJSON_LANG=en` | English error messages |
| `EXPATJSON_PURE=1` | build without the native module |
| `EXPATJSON_REQUIRE_NATIVE=1` | fail the build if the native module cannot be built |

## Performance

Measured on Windows 10, Python 3.11 (generated documents, median of 7 runs, other work running on the same
PC). Results depend on documents and platform; run `python bench/bench.py`.

| Parser | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## Contributing

Please open an [issue](https://github.com/solitary-coffee/expatjson/issues) for bugs and ideas.

```bash
git clone https://github.com/solitary-coffee/expatjson.git
cd expatjson
pip install -e .
python -m unittest discover -s tests -v
```

See the [CHANGELOG](https://github.com/solitary-coffee/expatjson/blob/main/CHANGELOG.md) and [SECURITY](https://github.com/solitary-coffee/expatjson/blob/main/SECURITY.md).

## Contact

[GitHub Issues](https://github.com/solitary-coffee/expatjson/issues) or <kikukazu.kk0226@gmail.com>. Report security problems privately; do not send confidential
documents.

## License

[MIT License](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE) © 孤独のコーヒー

Bundles [Expat](https://libexpat.github.io/) (MIT), see `third_party/expat/COPYING`. The native module is built
with [pybind11](https://github.com/pybind/pybind11) (BSD-3-Clause).
