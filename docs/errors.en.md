# Error handling

Every parsing failure is an `ExpatJsonError`, which is also a `ValueError`.

## Hierarchy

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

## Handle causes separately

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

## Information on an error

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

## Error codes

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

## Logging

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
