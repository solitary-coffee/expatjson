"""expatjson: convert XML to dict / JSON quickly and safely.

Works with the Python standard library only. When the prebuilt native module is
available it is used automatically and produces the same results.

Author: 孤独のコーヒー
"""
from __future__ import annotations

import base64
import binascii
import codecs
import json
import os
import re
import zlib
from typing import Any, Dict, Optional, Union

from . import _pure
from .errors import (BackendUnavailableError, CompressionError, DepthLimitError, EncodingError, ExpatJsonError, FileReadError,
                     ForbiddenXMLError, InputTypeError, SizeLimitError, XMLSyntaxError, code_for_expat,
                     set_language)

__version__ = "0.1.0"
__author__ = "孤独のコーヒー"
__all__ = [
    "parse", "parse_file", "parse_gzip", "parse_gzip_base64", "to_json", "backend", "as_list", "get_path",
    "set_language", "ExpatJsonError", "XMLSyntaxError", "EncodingError", "SizeLimitError", "DepthLimitError",
    "ForbiddenXMLError", "InputTypeError", "CompressionError", "FileReadError", "BackendUnavailableError",
    "DEFAULT_MAX_SIZE",
    "DEFAULT_MAX_DEPTH", "__version__",
]

DEFAULT_MAX_SIZE = 20 * 1024 * 1024
DEFAULT_MAX_DEPTH = 200
_SNIPPET = 30
XMLInput = Union[str, bytes, bytearray, memoryview]
_DECLARED = re.compile(rb"^(?:\xef\xbb\xbf)?<\?xml[^>]*?\sencoding\s*=\s*[\"']([A-Za-z][A-Za-z0-9._-]*)[\"']")
# encodings Expat reads by itself; any other name Python knows is converted to UTF-8 first
_EXPAT_ENCODINGS = ("utf-8", "utf-16", "utf-16-le", "utf-16-be", "iso8859-1", "ascii")
_UTF16_STARTS = (b"\xff\xfe", b"\xfe\xff", b"<\x00?\x00", b"\x00<\x00?")

_native = None
if os.environ.get("EXPATJSON_BACKEND", "auto") != "python":
    try:
        from . import _speedups as _native  # type: ignore[attr-defined,no-redef]
    except ImportError:
        _native = None


def backend() -> str:
    """Name of the parser used by ``backend="auto"``: ``"native"`` or ``"python"``."""
    return "native" if _native is not None else "python"


def _snippet(data: bytes, offset: int) -> Optional[str]:
    if offset < 0 or not data:
        return None
    part = data[max(0, offset - _SNIPPET):offset + _SNIPPET]
    return part.decode("utf-8", "replace").replace("\r", " ").replace("\n", " ")


def _convert(failure: ValueError, data: bytes) -> ExpatJsonError:
    kind, number, line, column, offset = failure.args
    position = {"line": int(line), "column": int(column) + 1, "byte_offset": int(offset),
                "snippet": _snippet(data, int(offset))}
    if kind == "depth":
        return DepthLimitError(**position)
    if kind == "forbidden":
        return ForbiddenXMLError(**position)
    if kind == "size":
        return SizeLimitError()
    code = "encoding" if kind == "encoding" else code_for_expat(number, has_element=b"<" in data)
    cls = EncodingError if code == "encoding" else XMLSyntaxError
    return cls(code, **position)


def _prepare(data: bytes) -> "tuple[bytes, bool]":
    """Checks and conversions shared by both parsers, so that they behave the same.

    Returns the bytes to parse and whether they must be read as UTF-8.
    """
    if data.startswith(_UTF16_STARTS):
        return data, False
    nul = data.find(b"\x00")
    if nul >= 0:      # never legal in XML (UTF-16 needs a byte order mark or an XML declaration)
        line_start = data.rfind(b"\n", 0, nul) + 1
        raise XMLSyntaxError("invalid_character", line=data.count(b"\n", 0, nul) + 1, column=nul - line_start + 1,
                             byte_offset=nul, snippet=_snippet(data, nul))
    declared = _DECLARED.match(data[:200])
    if not declared:
        return data, False
    name = declared.group(1).decode("ascii")
    try:
        codec = codecs.lookup(name)
        if codec.name in _EXPAT_ENCODINGS:
            return data, False
        text = data.decode(codec.name)
        if not isinstance(text, str):
            raise LookupError(name)
        return text.encode("utf-8"), True
    except (LookupError, ValueError) as error:
        offset = getattr(error, "start", None)
        raise EncodingError(detail=name, byte_offset=offset) from None


def parse(xml: XMLInput, *, max_size: int = DEFAULT_MAX_SIZE, max_depth: int = DEFAULT_MAX_DEPTH,
          backend: str = "auto") -> Dict[str, Any]:
    """Parse XML into plain ``dict`` / ``list`` / ``str`` / ``None`` values.

    The shape follows the common XML-to-dict convention: attributes are ``"@name"``, text next to
    attributes or children is ``"#text"``, repeated elements become a list, empty elements are ``None``
    and surrounding whitespace is removed.

    Args:
        xml: the document as ``str`` or bytes-like object.
        max_size: maximum size in bytes.
        max_depth: maximum element nesting.
        backend: ``"auto"`` (native if available), ``"native"`` (force the native module; raises
            BackendUnavailableError when it is missing) or ``"python"`` (force pure Python).

    Raises:
        ExpatJsonError: (a ``ValueError``) on invalid, too large, too deep or forbidden input.
    """
    if backend not in ("auto", "native", "python"):
        raise ValueError("backend must be 'auto', 'native' or 'python'")
    if backend == "native" and _native is None:
        raise BackendUnavailableError()
    utf8 = isinstance(xml, str)
    if utf8:
        if len(xml) > max_size:      # every character is at least one byte
            raise SizeLimitError(detail=f"limit {max_size} bytes")
        try:
            data = xml.encode("utf-8")
        except UnicodeEncodeError as error:
            raise EncodingError(detail=f"character {error.start}") from None
    elif isinstance(xml, (bytes, bytearray, memoryview)):
        data = bytes(xml)
    else:
        raise InputTypeError(detail=type(xml).__name__)
    if len(data) > max_size:
        raise SizeLimitError(detail=f"limit {max_size} bytes")
    if max_depth < 1:
        raise ValueError("max_depth must be at least 1")

    if not utf8:
        data, utf8 = _prepare(data)
    elif b"\x00" in data:
        data, utf8 = _prepare(data)
        utf8 = True
    if backend != "python" and _native is not None:
        try:
            return _native.parse(data, utf8, max_depth)
        except _native.ParseFailure as failure:
            raise _convert(failure, data) from None
    try:
        return _pure.parse(data, utf8, max_depth)
    except _pure.ParseFailure as failure:
        raise _convert(failure, data) from None


def to_json(xml: XMLInput, *, indent: Optional[int] = None, ensure_ascii: bool = False, **options: Any) -> str:
    """Parse XML and return it as a JSON string. Extra options are passed to :func:`parse`."""
    return json.dumps(parse(xml, **options), ensure_ascii=ensure_ascii, indent=indent,
                      separators=None if indent is not None else (",", ":"))


def parse_file(path: "str | os.PathLike[str]", **options: Any) -> Dict[str, Any]:
    """Read and parse a file (never more than ``max_size`` bytes are read)."""
    limit = options.get("max_size", DEFAULT_MAX_SIZE)
    try:
        with open(path, "rb") as stream:
            data = stream.read(limit + 1)
    except OSError as error:
        raise FileReadError(detail=type(error).__name__) from error
    return parse(data, **options)


def parse_gzip(data: "bytes | bytearray | memoryview", **options: Any) -> Dict[str, Any]:
    """Decompress gzip data (bounded by ``max_size``) and parse it."""
    limit = options.get("max_size", DEFAULT_MAX_SIZE)
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise InputTypeError(detail=type(data).__name__)
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        raw = decompressor.decompress(bytes(data), limit + 1)
    except zlib.error:
        raise CompressionError() from None
    if len(raw) > limit or decompressor.unconsumed_tail:
        raise SizeLimitError(detail=f"limit {limit} bytes")
    if not decompressor.eof:
        raise CompressionError()
    return parse(raw, **options)


def parse_gzip_base64(data: "str | bytes", **options: Any) -> Dict[str, Any]:
    """Decode Base64, then behave like :func:`parse_gzip`."""
    if not isinstance(data, (str, bytes, bytearray)):
        raise InputTypeError(detail=type(data).__name__)
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        raise CompressionError(detail="base64") from None
    return parse_gzip(raw, **options)


def as_list(value: Any) -> list:
    """Repeated elements as a list, also when there is only one (or none)."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def get_path(document: Any, *keys: "str | int", default: Any = None) -> Any:
    """Walk nested results without ``KeyError``: ``get_path(doc, "feed", "entry", 0, "title")``."""
    current = document
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        elif isinstance(current, list) and isinstance(key, int) and -len(current) <= key < len(current):
            current = current[key]
        else:
            return default
    return current
