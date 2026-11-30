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
    "empty": ("No XML element found", "XML の要素がありません",
              "Check that the input is not empty.", "入力が空になっていないか確認してください。"),
    "syntax": ("XML syntax error", "XML の構文が正しくありません",
               "Check for stray '<' or '&' and unmatched quotes. Write '&' as '&amp;'.",
               "余分な「<」「&」や、閉じていない引用符がないか確認してください。「&」は「&amp;」と書きます。"),
    "mismatched_tag": ("Mismatched tag", "開始タグと終了タグが対応していません",
                       "Close elements in the reverse order of opening them.",
                       "タグは、開いた順と逆の順に閉じてください。"),
    "unclosed": ("Unexpected end of document", "XML が途中で終わっています",
                 "Check that the data was read or received completely.",
                 "読み込みや受信が最後まで終わっているか確認してください。"),
    "duplicate_attribute": ("Duplicate attribute", "同じ属性が重複しています",
                            "An element can have only one attribute of each name.",
                            "1 つの要素に、同じ名前の属性は 1 つしか書けません。"),
    "undefined_entity": ("Undefined entity", "未定義の実体参照があります",
                         "Use &amp; &lt; &gt; &apos; &quot; or numeric character references.",
                         "使える実体参照は &amp; &lt; &gt; &apos; &quot; と、数値文字参照だけです。"),
    "junk_after_document": ("Extra content after the root element", "ルート要素の後ろに余分な内容があります",
                            "A document can have only one root element.", "ルート要素は 1 つだけにしてください。"),
    "invalid_character": ("Invalid character or token", "XML で使えない文字があります",
                          "Remove control characters.", "制御文字などを取り除いてください。"),
    "misplaced_declaration": ("The XML declaration must be at the start", "XML 宣言は先頭に書く必要があります",
                              "Remove anything before '<?xml'.", "「<?xml」より前の空白や改行を削除してください。"),
    "encoding": ("Unknown or wrong character encoding", "文字コードを判別できないか、宣言と一致しません",
                 "Use UTF-8, or decode the data yourself and pass a str.",
                 "UTF-8 を使うか、自分でデコードした str を渡してください。"),
    "size": ("Input exceeds the size limit", "入力サイズが上限を超えています",
             "Raise max_size only for trusted input.", "信頼できる入力であれば、max_size で上限を変更できます。"),
    "depth": ("Elements are nested deeper than the limit", "要素の階層が上限を超えています",
              "Raise max_depth only for trusted input.", "信頼できる入力であれば、max_depth で上限を変更できます。"),
    "forbidden": ("DOCTYPE and entity declarations are not allowed", "DOCTYPE と実体宣言には対応していません",
                  "Remove the DTD. It is rejected to prevent XXE and entity expansion attacks.",
                  "DTD を削除してください。XXE などの攻撃を防ぐため、受け付けていません。"),
    "input_type": ("Input must be str, bytes, bytearray or memoryview",
                   "入力には str、bytes、bytearray、memoryview のいずれかを指定してください",
                   "Open files in binary mode, or use parse_file().",
                   "ファイルはバイナリモードで開くか、parse_file() を使ってください。"),
    "compression": ("Invalid or truncated compressed data", "圧縮データが壊れているか、途中で切れています",
                    "Check that the data was received completely.", "データを最後まで受信できているか確認してください。"),
    "file": ("Cannot read the file", "ファイルを読み込めません",
             "Check the path and permissions.", "パスと読み取り権限を確認してください。"),
    "backend": ("The native extension is not available", "ネイティブ拡張を読み込めません",
                "Install a prebuilt wheel, build it with a C++ compiler, or use backend='auto'.",
                "ビルド済みの wheel を入れるか C++ コンパイラでビルドするか、backend='auto' を指定してください。"),
    "internal": ("Failed to parse the XML", "XML の解析に失敗しました",
                 "Please report it with a minimal example.", "再現できる最小の例を添えて、不具合を報告してください。"),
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
            text += (f"（{self.line} 行目 {self.column} 文字目）" if language == "ja"
                     else f" (line {self.line}, column {self.column})")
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
