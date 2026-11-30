"""Exceptions raised by expatjson, with English and Japanese explanations."""
from __future__ import annotations

import os
from typing import Any, Dict, Optional, Tuple
from xml.parsers import expat

__all__ = [
    "ExpatJsonError", "XMLSyntaxError", "EncodingError", "SizeLimitError", "DepthLimitError",
    "ForbiddenXMLError", "InputTypeError", "CompressionError", "FileReadError", "BackendUnavailableError",
    "set_language",
]

_LANGUAGES = ("en", "ja")
_language = os.environ.get("EXPATJSON_LANG", "ja")
if _language not in _LANGUAGES:
    _language = "ja"


def set_language(language: str) -> None:
    """エラーの説明の言語を選ぶ（``"ja"``（初期設定）か ``"en"``）。 Choose the language of ``str(error)``."""
    global _language
    if language not in _LANGUAGES:
        raise ValueError("language must be 'en' or 'ja'")
    _language = language


# code -> (English message, Japanese message, English hint, Japanese hint)
MESSAGES: Dict[str, Tuple[str, str, str, str]] = {
    "empty": ("The document is empty or has no element", "文書が空か、要素がありません",
              "Pass a complete XML document.", "XML 文書の全体を渡してください。"),
    "syntax": ("Not well-formed XML", "XML の書き方が正しくありません",
               "Check '<', '&' and quotes near the position. Write '&' as '&amp;'.",
               "位置の近くの「<」「&」引用符を確かめてください。「&」は「&amp;」と書きます。"),
    "mismatched_tag": ("Mismatched tag", "開始タグと終了タグが一致しません",
                       "Close elements in the reverse order they were opened.",
                       "要素は開いた順と逆の順で閉じてください。"),
    "unclosed": ("The document ends before it is complete", "文書が途中で終わっています",
                 "The data may be truncated. Check that it was fully read or downloaded.",
                 "データが途中で切れている可能性があります。読み込みや受信が完了したか確かめてください。"),
    "duplicate_attribute": ("Duplicate attribute", "同じ属性が 2 回書かれています",
                            "Keep only one attribute of each name.", "同じ名前の属性は 1 つにしてください。"),
    "undefined_entity": ("Undefined entity", "定義されていない実体参照です",
                         "Only &amp; &lt; &gt; &apos; &quot; and numeric references are available.",
                         "使えるのは &amp; &lt; &gt; &apos; &quot; と数値参照だけです。"),
    "junk_after_document": ("Content after the root element", "ルート要素の後に余分な内容があります",
                            "An XML document has exactly one root element.",
                            "XML 文書のルート要素は 1 つだけです。"),
    "invalid_character": ("Invalid character or token", "使えない文字か記号があります",
                          "Control characters are not allowed in XML.", "制御文字は XML に書けません。"),
    "misplaced_declaration": ("The XML declaration is not at the start", "XML 宣言が先頭にありません",
                              "Remove blank lines or characters before '<?xml'.",
                              "「<?xml」より前の空行や文字を取り除いてください。"),
    "encoding": ("Unknown or incorrect character encoding", "文字コードが不明か、宣言と一致しません",
                 "Use UTF-8, or pass a str that you decoded yourself.",
                 "UTF-8 を使うか、自分で文字列に変換した str を渡してください。"),
    "size": ("The document is larger than the limit", "文書が上限より大きすぎます",
             "Raise max_size only for input you trust.", "max_size は信頼できる入力に限って増やしてください。"),
    "depth": ("The elements are nested deeper than the limit", "要素の入れ子が上限より深すぎます",
              "Raise max_depth only for input you trust.", "max_depth は信頼できる入力に限って増やしてください。"),
    "forbidden": ("DOCTYPE and entity declarations are not allowed", "DOCTYPE と実体の宣言は使えません",
                  "Remove the DTD. This protects against entity expansion and external entity attacks.",
                  "DTD を取り除いてください。実体の展開や外部実体を使う攻撃を防ぐためです。"),
    "input_type": ("The input must be str, bytes, bytearray or memoryview",
                   "入力は str・bytes・bytearray・memoryview にしてください",
                   "Read the file in binary mode, or use parse_file().",
                   "ファイルはバイナリで読むか、parse_file() を使ってください。"),
    "compression": ("The gzip data is broken or incomplete", "gzip のデータが壊れているか、途中で切れています",
                    "Check that the whole compressed payload was received.",
                    "圧縮データの全体を受け取れたか確かめてください。"),
    "file": ("The file could not be read", "ファイルを読み込めません",
             "Check the path and the permissions.", "ファイルの場所と権限を確かめてください。"),
    "backend": ("The native accelerator is not available", "高速版（ネイティブ）が使えません",
                "Install a prebuilt wheel or a C++ compiler and reinstall, or use backend='auto'.",
                "ビルド済みの wheel か C++ コンパイラを入れて入れ直すか、backend='auto' を使ってください。"),
    "internal": ("The XML parser failed", "XML の解析に失敗しました",
                 "Please report this with a minimal example.", "最小の再現例を添えて報告してください。"),
}

_EXPAT_CODES = {
    "XML_ERROR_NO_ELEMENTS": "unclosed",
    "XML_ERROR_SYNTAX": "syntax",
    "XML_ERROR_INVALID_TOKEN": "invalid_character",
    "XML_ERROR_UNCLOSED_TOKEN": "unclosed",
    "XML_ERROR_PARTIAL_CHAR": "unclosed",
    "XML_ERROR_UNCLOSED_CDATA_SECTION": "unclosed",
    "XML_ERROR_TAG_MISMATCH": "mismatched_tag",
    "XML_ERROR_DUPLICATE_ATTRIBUTE": "duplicate_attribute",
    "XML_ERROR_JUNK_AFTER_DOC_ELEMENT": "junk_after_document",
    "XML_ERROR_UNDEFINED_ENTITY": "undefined_entity",
    "XML_ERROR_BAD_CHAR_REF": "invalid_character",
    "XML_ERROR_MISPLACED_XML_PI": "misplaced_declaration",
    "XML_ERROR_UNKNOWN_ENCODING": "encoding",
    "XML_ERROR_INCORRECT_ENCODING": "encoding",
}


def code_for_expat(number: int, *, has_element: bool = True) -> str:
    """Map an Expat error number to an expatjson error code."""
    name = next((n for n in _EXPAT_CODES
                 if expat.errors.codes.get(getattr(expat.errors, n, None)) == number), "")
    code = _EXPAT_CODES.get(name, "syntax")
    return "empty" if name == "XML_ERROR_NO_ELEMENTS" and not has_element else code


class ExpatJsonError(ValueError):
    """Base class of every error raised by expatjson.

    Attributes:
        code: short machine readable identifier, for example ``"mismatched_tag"``.
        line: 1-based line number, or ``None``.
        column: 1-based column number, or ``None``.
        byte_offset: 0-based byte offset in the parsed data, or ``None``.
        snippet: short excerpt around the position (never the whole document), or ``None``.
    """

    default_code = "internal"

    def __init__(self, code: Optional[str] = None, *, line: Optional[int] = None, column: Optional[int] = None,
                 byte_offset: Optional[int] = None, snippet: Optional[str] = None, detail: str = "") -> None:
        self.code = code or self.default_code
        self.line = line
        self.column = column
        self.byte_offset = byte_offset
        self.snippet = snippet
        self.detail = detail
        super().__init__(self.code)

    def message(self, language: Optional[str] = None) -> str:
        """Description with the position. The snippet is never included."""
        language = language or _language
        text = MESSAGES.get(self.code, MESSAGES["internal"])[1 if language == "ja" else 0]
        if self.detail:
            text += f" ({self.detail})"
        if self.line is not None:
            text += (f"（{self.line} 行 {self.column} 文字目）" if language == "ja"
                     else f" at line {self.line}, column {self.column}")
        return text

    def hint(self, language: Optional[str] = None) -> str:
        """How to fix the problem."""
        language = language or _language
        return MESSAGES.get(self.code, MESSAGES["internal"])[3 if language == "ja" else 2]

    def to_dict(self, language: Optional[str] = None, *, include_snippet: bool = False) -> Dict[str, Any]:
        """JSON friendly form, for logs and API responses. No document content unless requested."""
        data = {"error": type(self).__name__, "code": self.code, "message": self.message(language),
                "hint": self.hint(language), "line": self.line, "column": self.column,
                "byte_offset": self.byte_offset}
        if include_snippet:
            data["snippet"] = self.snippet
        return data

    def __str__(self) -> str:
        return self.message()


class XMLSyntaxError(ExpatJsonError):
    """The document is not well-formed."""
    default_code = "syntax"


class EncodingError(XMLSyntaxError):
    """The character encoding is unknown or wrong."""
    default_code = "encoding"


class SizeLimitError(ExpatJsonError):
    """The input is larger than ``max_size``."""
    default_code = "size"


class DepthLimitError(ExpatJsonError):
    """Elements are nested deeper than ``max_depth``."""
    default_code = "depth"


class ForbiddenXMLError(ExpatJsonError):
    """A DOCTYPE or entity declaration was found."""
    default_code = "forbidden"


class InputTypeError(ExpatJsonError, TypeError):
    """The input has an unsupported type."""
    default_code = "input_type"


class CompressionError(ExpatJsonError):
    """The gzip payload is broken or truncated."""
    default_code = "compression"


class FileReadError(ExpatJsonError, OSError):
    """The file could not be read."""
    default_code = "file"


class BackendUnavailableError(ExpatJsonError, ImportError):
    """``backend="native"`` was requested but the native module is not installed."""
    default_code = "backend"
