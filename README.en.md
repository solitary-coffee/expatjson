# expatjson

[日本語版 README](README.md)

Convert XML to a Python `dict` or to JSON. Fast, safe by default, and **only Python is required**.

- No dependencies. Uses the standard library's Expat.
- Prebuilt wheels contain a native accelerator that is used automatically. No compiler needed.
  Where it is not available, the pure Python parser gives the same results.
- DOCTYPE and entity declarations are rejected. Size and nesting depth are limited.
- Detailed errors with line, column, error code and a hint, in Japanese (default) or English.

## Install

| How | Command | Native accelerator |
|---|---|---|
| Wheel from [Releases](https://github.com/solitary-coffee/expatjson/releases) | `pip install <downloaded .whl>` | Included, nothing else needed |
| From GitHub | `pip install git+https://github.com/solitary-coffee/expatjson.git` | Built if a C++ compiler is found, otherwise pure Python |
| From PyPI (once published) | `pip install expatjson` | Included on the platforms below |

### Where the prebuilt native accelerator is available

| OS | CPU | Python |
|---|---|---|
| Windows | x86-64, ARM64 (3.11+) | 3.9 – 3.14 |
| Linux (glibc, musl) | x86-64, ARM64 | 3.9 – 3.14 |
| macOS | Intel, Apple silicon | 3.9 – 3.14 |

Wheels are built and tested by the [Wheels workflow](https://github.com/solitary-coffee/expatjson/actions/workflows/wheels.yml); a release lists
the exact files. On any other platform the pure Python parser is used automatically.

### Getting the accelerator, step by step

1. Check your environment: `python -c "import platform,sys; print(sys.version, platform.system(), platform.machine())"`
2. Download the matching wheel. The file name shows Python (`cp312`) and platform (`win_amd64`,
   `manylinux..._x86_64`, `macosx_..._arm64`).
3. `python -m pip install ./expatjson-<version>-<tags>.whl`
4. Verify: `python -c "import expatjson; print(expatjson.backend())"` prints `native`.

If it prints `python`, no prebuilt wheel matched. To build it yourself, install a C++ compiler and reinstall:

| OS | Compiler |
|---|---|
| Windows | [Build Tools for Visual Studio](https://visualstudio.microsoft.com/visual-cpp-build-tools/), workload "Desktop development with C++" |
| Debian / Ubuntu | `sudo apt install build-essential python3-dev` |
| Fedora / RHEL | `sudo dnf install gcc-c++ python3-devel` |
| macOS | `xcode-select --install` |

```
EXPATJSON_REQUIRE_NATIVE=1 pip install --no-cache-dir --force-reinstall git+https://github.com/solitary-coffee/expatjson.git
```

(PowerShell: `$env:EXPATJSON_REQUIRE_NATIVE="1"` before `pip install`.) With this variable the
installation fails with the compiler's message instead of silently falling back.

## Use

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>Coffee</title><tag>a</tag><tag>b</tag></book>')
# {'book': {'@id': '1', 'title': 'Coffee', 'tag': ['a', 'b']}}

expatjson.to_json("<a><b>1</b></a>")          # '{"a":{"b":"1"}}'
expatjson.parse_file("data.xml")
expatjson.parse_gzip(payload)
expatjson.as_list(expatjson.get_path(doc, "book", "tag"))
expatjson.backend()                            # 'native' or 'python'
```

Command line:

```
python -m expatjson data.xml --indent 2 -o data.json
```

## Result shape

| XML | Result |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

All values are strings. Surrounding whitespace is removed. Comments and processing instructions are
ignored. Namespace prefixes are kept as written. The order between text and child elements is not kept.

## Errors

Every error is an `ExpatJsonError`, which is also a `ValueError`.

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    error.code            # 'mismatched_tag'
    error.line, error.column
    error.message("en"), error.hint("en")
    error.to_dict()       # contains no document content
    error.snippet         # short excerpt around the position
```

Messages are in Japanese by default. Use `expatjson.set_language("en")` or the environment variable
`EXPATJSON_LANG=en` for English (command line: `--lang en`).

| Class | `code` | Cause |
|---|---|---|
| `XMLSyntaxError` | `empty`, `syntax`, `mismatched_tag`, `unclosed`, `duplicate_attribute`, `undefined_entity`, `junk_after_document`, `invalid_character`, `misplaced_declaration` | Not well-formed |
| `EncodingError` | `encoding` | Unknown or wrong encoding |
| `SizeLimitError` | `size` | Larger than `max_size` (default 20 MiB) |
| `DepthLimitError` | `depth` | Deeper than `max_depth` (default 200) |
| `ForbiddenXMLError` | `forbidden` | DOCTYPE or entity declaration |
| `InputTypeError` (also `TypeError`) | `input_type` | Not `str` or bytes |
| `CompressionError` | `compression` | Broken gzip or Base64 |
| `FileReadError` (also `OSError`) | `file` | The file cannot be read |

The native and Python parsers may use different Expat versions. For unusual malformed input the
reported code or column can differ slightly between them.

## Environment variables

| Name | Effect |
|---|---|
| `EXPATJSON_BACKEND=python` | Do not load the native module |
| `EXPATJSON_LANG=en` | English error messages |
| `EXPATJSON_PURE=1` | Build without the native module |
| `EXPATJSON_REQUIRE_NATIVE=1` | Fail the build if the native module cannot be built |

## Performance

Run `python bench/bench.py` on your machine. Results depend on the documents and the platform.

Measured on Windows 10, Python 3.11 (median of 7 runs, generated documents, other work running on the same PC):

| Parser | 1.5 KiB | 149 KiB | 3 MiB |
|---|---|---|---|
| expatjson (native) | 0.18 ms | 11.2 ms | 264 ms |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## Contact

Questions and bug reports: [GitHub Issues](https://github.com/solitary-coffee/expatjson/issues) or <kikukazu.kk0226@gmail.com>.
Report security problems privately, see [SECURITY.md](SECURITY.md). Do not send confidential documents.

## License

MIT © 孤独のコーヒー. Bundles [Expat](https://libexpat.github.io/) (MIT), see `third_party/expat/COPYING`.
The native module is built with [pybind11](https://github.com/pybind/pybind11) (BSD-3-Clause).
