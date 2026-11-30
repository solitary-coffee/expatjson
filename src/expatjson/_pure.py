"""Pure Python parser on top of the standard library's Expat binding."""
from __future__ import annotations

from typing import Any, Dict
from xml.parsers import expat


class ParseFailure(ValueError):
    """args: (kind, expat_error_number, line, column, byte_offset) -- same as the native module."""


def parse(data: bytes, utf8: bool, max_depth: int) -> Dict[str, Any]:
    parser = expat.ParserCreate("utf-8" if utf8 else None)
    parser.ordered_attributes = True
    parser.buffer_text = True
    stack: list = []
    names: Dict[str, str] = {}
    result: Dict[str, Any] = {}

    def refuse(kind: str) -> None:
        raise ParseFailure(kind, 0, parser.CurrentLineNumber, parser.CurrentColumnNumber, parser.CurrentByteIndex)

    def start(name: str, attributes: list) -> None:
        if len(stack) >= max_depth:
            refuse("depth")
        item = {}
        for index in range(0, len(attributes), 2):
            key = attributes[index]
            prefixed = names.get(key)
            if prefixed is None:
                prefixed = names[key] = "@" + key
            item[prefixed] = attributes[index + 1]
        stack.append((name, item, []))

    def characters(value: str) -> None:
        if stack:
            stack[-1][2].append(value)

    def end(_name: str) -> None:
        name, item, content = stack.pop()
        text = "".join(content).strip() if content else ""
        if not item:
            value: Any = text or None
        else:
            if text:
                item["#text"] = text
            value = item
        if not stack:
            result[name] = value
            return
        siblings = stack[-1][1]
        if name not in siblings:
            siblings[name] = value
        elif isinstance(siblings[name], list):
            siblings[name].append(value)
        else:
            siblings[name] = [siblings[name], value]

    def forbidden(*_args: Any) -> None:
        refuse("forbidden")

    parser.StartElementHandler = start
    parser.CharacterDataHandler = characters
    parser.EndElementHandler = end
    parser.StartDoctypeDeclHandler = forbidden
    parser.EntityDeclHandler = forbidden
    try:
        parser.Parse(data, True)
    except expat.ExpatError as error:
        raise ParseFailure("expat", error.code, error.lineno, error.offset, parser.ErrorByteIndex) from None
    except LookupError:      # an encoding name Python does not know
        raise ParseFailure("encoding", 0, 1, 0, 0) from None
    except ValueError as error:
        if isinstance(error, ParseFailure):
            raise
        raise ParseFailure("encoding", 0, parser.CurrentLineNumber, parser.CurrentColumnNumber,
                           parser.CurrentByteIndex) from None
    return result
