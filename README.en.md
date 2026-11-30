# expatjson

[![PyPI](https://img.shields.io/pypi/v/expatjson.svg)](https://pypi.org/project/expatjson/)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](https://pypi.org/project/expatjson/#files)
[![OS](https://img.shields.io/badge/os-Windows%20%7C%20Linux%20%7C%20macOS-555555)](https://pypi.org/project/expatjson/#files)
[![Arch](https://img.shields.io/badge/arch-x86--64%20%7C%20ARM64-555555)](https://pypi.org/project/expatjson/#files)
[![Wheel](https://img.shields.io/pypi/wheel/expatjson.svg)](https://pypi.org/project/expatjson/#files)
[![CI](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml/badge.svg)](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE)

Convert XML to a Python `dict` or to JSON. Parsing is done by Expat.
No dependencies. Prebuilt wheels include a C++ extension, so you do not need a compiler.

[日本語](https://github.com/solitary-coffee/expatjson/blob/main/README.md) | English

**Documentation:** <https://solitary-coffee.github.io/expatjson/en/>

```bash
pip install expatjson
```

## Contents

- [Features](#features)
- [Performance](#performance)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Choosing the parser](#choosing-the-parser)
- [Conversion rules](#conversion-rules)
- [Single value or list](#single-value-or-list)
- [Error handling](#error-handling)
- [API reference](#api-reference)
- [Contributing](#contributing)
- [Contact](#contact)
- [License](#license)

## Features

- Uses the C++ extension when available, otherwise a pure Python implementation.
- Needs only the standard library.
- Rejects DTDs and entity declarations, and limits input size and nesting depth.
- Errors carry a line, column and error code, with messages in Japanese (default) or English.
- Attributes become `@name`, text becomes `#text`, repeated elements become lists.

## Performance

Measured on Windows 10, Python 3.11 (generated documents, median of 7 runs). Results depend on documents and
platform; run `python bench/bench.py`.

| Parser | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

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
python -c "import expatjson; print(expatjson.backend())"   # native or python
```

<details>
<summary>It prints <code>python</code> (build the C++ extension)</summary>

Other platforms use the pure Python parser. To use the C++ extension, install a C++ compiler and reinstall.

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

## Choosing the parser

The `backend` argument selects the parser. It also works with `to_json`, `parse_file` and `parse_gzip`.

| Value | Behaviour |
|---|---|
| `"auto"` (default) | use the C++ extension if present, otherwise Python |
| `"native"` | require the C++ extension; raise `BackendUnavailableError` if it cannot be loaded |
| `"python"` | always use the Python implementation |

Use `"native"` when a silent fallback is not acceptable, and `"python"` to compare behaviour or to narrow down a
problem.

```python
doc = expatjson.parse("<a>1</a>", backend="python")

try:
    doc = expatjson.parse("<a>1</a>", backend="native")
except expatjson.BackendUnavailableError as error:
    print(error, error.hint())
```

```bash
expatjson data.xml --backend native              # require the C++ extension
expatjson data.xml --backend python              # force pure Python
EXPATJSON_BACKEND=python python your_app.py      # never load the C++ extension
```

## Conversion rules

| XML | Result |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1"/>` | `{"a": {"@x": "1"}}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b></a>` | `{"a": {"b": "1"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

- All values are strings; nothing is converted to numbers or booleans.
- Surrounding whitespace is removed. Comments and processing instructions are ignored.
- Namespace prefixes are kept as written.
- The order between text and child elements is not kept.

## Single value or list

**One element of a name under a parent gives a single value; two or more give a list.** The shape therefore
depends on the number of elements.

```python
print(expatjson.parse("<list><item>A</item></list>"))
# {'list': {'item': 'A'}}                       one -> string

print(expatjson.parse("<list><item>A</item><item>B</item></list>"))
# {'list': {'item': ['A', 'B']}}                two or more -> list

print(expatjson.parse("<list/>"))
# {'list': None}                                none -> the element is absent
```

The same applies to elements with attributes.

```python
print(expatjson.parse('<list><item id="1">A</item></list>'))
# {'list': {'item': {'@id': '1', '#text': 'A'}}}

print(expatjson.parse('<list><item id="1">A</item><item id="2">B</item></list>'))
# {'list': {'item': [{'@id': '1', '#text': 'A'}, {'@id': '2', '#text': 'B'}]}}
```

Elements of the same name are collected into one list even when other elements come between them.

```python
print(expatjson.parse("<r><a>1</a><b>x</b><a>2</a></r>"))
# {'r': {'a': ['1', '2'], 'b': 'x'}}
```

### Handle any number the same way

`as_list` gives a list for none, one or many. `get_path` never raises `KeyError`.

```python
for xml in ("<list/>", "<list><item>A</item></list>", "<list><item>A</item><item>B</item></list>"):
    doc = expatjson.parse(xml)
    print(expatjson.as_list(expatjson.get_path(doc, "list", "item")))
# []
# ['A']
# ['A', 'B']
```

## Error handling

Every parsing failure is an `ExpatJsonError`, which is also a `ValueError`.

### Hierarchy

```text
ValueError
└── ExpatJsonError
    ├── XMLSyntaxError
    │   └── EncodingError
    ├── SizeLimitError
    ├── DepthLimitError
    ├── ForbiddenXMLError
    ├── InputTypeError            (also TypeError)
    ├── CompressionError
    ├── FileReadError             (also OSError)
    └── BackendUnavailableError   (also ImportError)
```

Invalid arguments (`backend="x"`, `max_depth=0`, `set_language("x")`) raise a plain `ValueError`.

### Handle causes separately

Put the more specific classes first.

```python
expatjson.set_language("en")

def load(data):
    try:
        return expatjson.parse(data)
    except expatjson.EncodingError as error:
        print("encoding:", error)
    except expatjson.XMLSyntaxError as error:
        print("not well-formed:", error.code, error.line, error.column)
    except (expatjson.SizeLimitError, expatjson.DepthLimitError) as error:
        print("limit:", error)
    except expatjson.ForbiddenXMLError as error:
        print("forbidden:", error)
    except expatjson.ExpatJsonError as error:
        print("other:", error, error.hint())
    return None

load("<a><b></a>")
load("<!DOCTYPE a><a/>")
```

### Information on an error

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)              # Mismatched tag (line 2, column 8)
    print(error.hint())
    print(error.code)         # mismatched_tag
    print(error.line)         # 2
    print(error.column)       # 8
    print(error.byte_offset)  # 11
    print(error.snippet)
    print(error.message("ja"))
    print(error.to_dict())
```

| Attribute / method | Meaning |
|---|---|
| `code` | stable short name; use it in conditions (message texts may change) |
| `line` / `column` | 1-based position, or `None` |
| `byte_offset` | 0-based offset in the parsed bytes, or `None` |
| `snippet` | excerpt around the position (up to 60 bytes), or `None` |
| `detail` | extra information (limit, encoding name, type name) |
| `message(lang)` | description with position, `"ja"` or `"en"` |
| `hint(lang)` | how to fix it |
| `to_dict(lang, include_snippet=False)` | `dict` for logs and API responses |

### Error codes

| `code` | Exception | Example | Fix |
|---|---|---|---|
| `empty` | `XMLSyntaxError` | empty string | pass the whole document |
| `unclosed` | `XMLSyntaxError` | `<a>` | check that all data was read |
| `mismatched_tag` | `XMLSyntaxError` | `<a><b></a></b>` | close in reverse order |
| `duplicate_attribute` | `XMLSyntaxError` | `<a x="1" x="2"/>` | keep one |
| `undefined_entity` | `XMLSyntaxError` | `<a>&nbsp;</a>` | use predefined or numeric references |
| `junk_after_document` | `XMLSyntaxError` | `<a/><b/>` | one root element |
| `invalid_character` | `XMLSyntaxError` | control or NUL characters | remove them |
| `misplaced_declaration` | `XMLSyntaxError` | space before `<?xml` | remove it |
| `syntax` | `XMLSyntaxError` | other mistakes | check `<`, `&` and quotes |
| `encoding` | `EncodingError` | unknown encoding name | use UTF-8 or pass `str` |
| `size` | `SizeLimitError` | larger than `max_size` | raise only for trusted input |
| `depth` | `DepthLimitError` | deeper than `max_depth` | raise only for trusted input |
| `forbidden` | `ForbiddenXMLError` | `<!DOCTYPE …>` | remove the DTD (cannot be enabled) |
| `input_type` | `InputTypeError` | `parse(None)` | pass `str` or bytes |
| `compression` | `CompressionError` | broken gzip or Base64 | check the payload |
| `file` | `FileReadError` | missing file | check path and permissions |
| `backend` | `BackendUnavailableError` | `backend="native"` without the module | reinstall or use `"auto"` |

### Logging

`str(error)` and `to_dict()` contain no document content. `snippet` does, so do not log it for sensitive data.

```python
import json
import logging

try:
    expatjson.parse("<a>")
except expatjson.ExpatJsonError as error:
    logging.warning(json.dumps(error.to_dict(), ensure_ascii=False))
```

Messages are Japanese by default; use `set_language("en")`, `EXPATJSON_LANG=en` or `--lang en`. The native and
Python parsers may use different Expat versions, so for unusual malformed input the code or column can differ
slightly.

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

`max_size` (default 20 MiB), `max_depth` (default 200) and `backend` work with every converting function.

| Environment variable | Effect |
|---|---|
| `EXPATJSON_BACKEND=python` | do not load the C++ extension |
| `EXPATJSON_LANG=en` | English error messages |
| `EXPATJSON_PURE=1` | do not build the C++ extension |
| `EXPATJSON_REQUIRE_NATIVE=1` | fail if the C++ extension cannot be built |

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

Bundles [Expat](https://libexpat.github.io/) (MIT), see `third_party/expat/COPYING`. The C++ extension is built
with [pybind11](https://github.com/pybind/pybind11) (BSD-3-Clause).
