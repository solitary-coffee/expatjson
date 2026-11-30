"""Behaviour, errors, safety and agreement between the Python and native parsers (original test data only)."""
import base64
import gzip
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest

import expatjson as xj

BACKENDS = ["python"] + (["native"] if xj.backend() == "native" else [])

SHAPES = [
    ("<a/>", {"a": None}),
    ("<a>  </a>", {"a": None}),
    ("<a> text </a>", {"a": "text"}),
    ('<a x="1"/>', {"a": {"@x": "1"}}),
    ('<a x="1">t</a>', {"a": {"@x": "1", "#text": "t"}}),
    ("<a><b>1</b><b>2</b><b/></a>", {"a": {"b": ["1", "2", None]}}),
    ("<a>x<b/>y</a>", {"a": {"b": None, "#text": "xy"}}),
    ('<n:a xmlns:n="urn:x"><n:b>1</n:b></n:a>', {"n:a": {"@xmlns:n": "urn:x", "n:b": "1"}}),
    ("<a><![CDATA[<raw> & ]]></a>", {"a": "<raw> &"}),
    ("<a>&amp;&lt;&#65;&#x3042;</a>", {"a": "&<Aあ"}),
    ("<?xml version='1.0'?><!--c--><a><!--c--><?pi x?>v</a>", {"a": "v"}),
    ("<a>　全角の空白　</a>", {"a": "全角の空白"}),
    ('<挨拶 言語="日本語">こんにちは 🎉</挨拶>', {"挨拶": {"@言語": "日本語", "#text": "こんにちは 🎉"}}),
]

ERRORS = [
    ("", xj.XMLSyntaxError, "empty"),
    ("<a>", xj.XMLSyntaxError, "unclosed"),
    ("<a><b></a></b>", xj.XMLSyntaxError, "mismatched_tag"),
    ('<a x="1" x="2"/>', xj.XMLSyntaxError, "duplicate_attribute"),
    ("<a>&nope;</a>", xj.XMLSyntaxError, "undefined_entity"),
    ("<a/><b/>", xj.XMLSyntaxError, "junk_after_document"),
    ("<a>\x01</a>", xj.XMLSyntaxError, "invalid_character"),
    (" <?xml version='1.0'?><a/>", xj.XMLSyntaxError, "misplaced_declaration"),
    (b"<?xml version='1.0' encoding='no-such-code'?><a/>", xj.EncodingError, "encoding"),
    (b"<a>\xff\xfe\xfd</a>", xj.XMLSyntaxError, "invalid_character"),
    ('<!DOCTYPE a SYSTEM "http://example.invalid/x.dtd"><a/>', xj.ForbiddenXMLError, "forbidden"),
    ('<!DOCTYPE a [<!ENTITY x "xxxxxxxxxx"><!ENTITY y "&x;&x;&x;">]><a>&y;</a>', xj.ForbiddenXMLError, "forbidden"),
    ('<!DOCTYPE a [<!ENTITY e SYSTEM "file:///etc/passwd">]><a>&e;</a>', xj.ForbiddenXMLError, "forbidden"),
]


class ShapeTest(unittest.TestCase):
    def test_shapes_for_str_bytes_and_every_backend(self):
        for text, expected in SHAPES:
            for backend in BACKENDS:
                for value in (text, text.encode("utf-8"), bytearray(text.encode()), memoryview(text.encode())):
                    with self.subTest(text=text, backend=backend, type=type(value).__name__):
                        self.assertEqual(xj.parse(value, backend=backend), expected)

    def test_encodings(self):
        for backend in ["auto"] + BACKENDS:
            for name in ("utf-16", "iso-8859-1", "shift_jis", "euc_jp", "cp932"):
                text = "<a>é</a>" if name == "iso-8859-1" else "<a>あ</a>"
                data = f"<?xml version='1.0' encoding='{name}'?>{text}".encode(name)
                with self.subTest(name=name, backend=backend):
                    self.assertEqual(xj.parse(data, backend=backend)["a"], text[3])

    def test_utf16_without_mark_and_nul(self):
        for backend in BACKENDS:
            data = "<?xml version='1.0' encoding='utf-16'?><a>x</a>".encode("utf-16-le")
            self.assertEqual(xj.parse(data, backend=backend), {"a": "x"})
            with self.assertRaises(xj.XMLSyntaxError) as caught:
                xj.parse("<a>\n<b>\x00</b></a>", backend=backend)
            self.assertEqual((caught.exception.code, caught.exception.line), ("invalid_character", 2))

    def test_str_ignores_declared_encoding(self):
        for backend in BACKENDS:
            self.assertEqual(xj.parse("<?xml version='1.0' encoding='iso-8859-1'?><a>é</a>", backend=backend),
                             {"a": "é"})

    def test_helpers_json_file_and_gzip(self):
        xml = "<r><i>1</i></r>"
        self.assertEqual(json.loads(xj.to_json(xml)), {"r": {"i": "1"}})
        self.assertEqual(xj.to_json("<a>あ</a>"), '{"a":"あ"}')
        document = xj.parse(xml)
        self.assertEqual(xj.as_list(xj.get_path(document, "r", "i")), ["1"])
        self.assertIsNone(xj.get_path(document, "r", "missing", 3))
        packed = gzip.compress(xml.encode())
        self.assertEqual(xj.parse_gzip(packed), document)
        self.assertEqual(xj.parse_gzip_base64(base64.b64encode(packed)), document)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "x.xml")
            with open(path, "wb") as stream:
                stream.write(xml.encode())
            self.assertEqual(xj.parse_file(path), document)
            done = subprocess.run([sys.executable, "-m", "expatjson", path], capture_output=True, check=True)
            self.assertEqual(json.loads(done.stdout), document)


class BadgeTest(unittest.TestCase):
    """README の版のバッジは、URL に版番号を入れる（入れないと、公開後も古い版の画像が残る）。"""

    def test_badge_urls_carry_the_current_version(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        project = os.path.join(root, "pyproject.toml")
        if not os.path.exists(os.path.join(root, "README.md")) or not os.path.exists(project):
            self.skipTest("source tree only")
        with open(project, encoding="utf-8") as stream:
            version = re.search(r'^version = "([^"]+)"', stream.read(), re.M).group(1)
        for name in ("README.md", "README.en.md", "docs/index.md", "docs/index.en.md"):
            path = os.path.join(root, name)
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf-8") as stream:
                found = re.findall(r"img\.shields\.io/pypi/[^)]*?[?&]v=([0-9.]+)", stream.read())
            self.assertEqual(found, [version] * 3, name)


class ErrorTest(unittest.TestCase):
    def test_every_error_type_code_and_position_agree_between_backends(self):
        for text, cls, code in ERRORS:
            seen = []
            for backend in BACKENDS:
                with self.subTest(text=text[:40], backend=backend):
                    with self.assertRaises(cls) as caught:
                        xj.parse(text, backend=backend)
                    error = caught.exception
                    self.assertEqual(error.code, code)
                    self.assertIsInstance(error, ValueError)
                    for language in ("en", "ja"):
                        self.assertTrue(error.message(language))
                        self.assertTrue(error.hint(language))
                    seen.append((type(error), error.code, error.line, error.column))
            self.assertEqual(len(set(seen)), 1, (text, seen))

    def test_position(self):
        for backend in BACKENDS:
            with self.assertRaises(xj.XMLSyntaxError) as caught:
                xj.parse("<a>\n  <b></c>\n</a>", backend=backend)
            self.assertEqual((caught.exception.line, caught.exception.column > 1), (2, True))

    def test_message_never_contains_the_document(self):
        with self.assertRaises(xj.XMLSyntaxError) as caught:
            xj.parse("<a>SECRET-VALUE<b></a>")
        error = caught.exception
        self.assertNotIn("SECRET", str(error))
        self.assertNotIn("SECRET", json.dumps(error.to_dict()))
        self.assertIn("snippet", error.to_dict(include_snippet=True))
        self.assertLessEqual(len(error.snippet), 60)

    def test_limits(self):
        deep = "<a>" * 201 + "</a>" * 201
        for backend in BACKENDS:
            self.assertTrue(xj.parse("<a>" * 200 + "</a>" * 200, backend=backend))
            with self.assertRaises(xj.DepthLimitError):
                xj.parse(deep, backend=backend)
            with self.assertRaises(xj.DepthLimitError):
                xj.parse("<a>" * 100000, backend=backend)
            with self.assertRaises(xj.SizeLimitError):
                xj.parse("<a>" + "x" * 100 + "</a>", max_size=50, backend=backend)
        with self.assertRaises(xj.SizeLimitError):
            xj.parse("<a>あああああ</a>", max_size=12)
        with self.assertRaises(xj.SizeLimitError):
            xj.parse_gzip(gzip.compress(b"<a>" + b"x" * 10_000_000 + b"</a>"), max_size=1000)

    def test_other_errors(self):
        for value in (None, 5, ["<a/>"]):
            with self.assertRaises(xj.InputTypeError) as caught:
                xj.parse(value)
            self.assertIsInstance(caught.exception, TypeError)
        with self.assertRaises(xj.EncodingError):
            xj.parse("<a>\udcff</a>")
        for broken in (b"not gzip", gzip.compress(b"<a/>")[:-5]):
            with self.assertRaises(xj.CompressionError):
                xj.parse_gzip(broken)
        with self.assertRaises(xj.CompressionError):
            xj.parse_gzip_base64("!!!")
        with self.assertRaises(xj.FileReadError) as caught:
            xj.parse_file(os.path.join(tempfile.gettempdir(), "expatjson-no-such-file.xml"))
        self.assertIsInstance(caught.exception, OSError)
        with self.assertRaises(ValueError):
            xj.parse("<a/>", backend="other")

    def test_forced_backend(self):
        self.assertEqual(xj.parse("<a>1</a>", backend="python"), {"a": "1"})
        saved = xj._native
        xj._native = None
        try:
            with self.assertRaises(xj.BackendUnavailableError) as caught:
                xj.parse("<a/>", backend="native")
            self.assertIsInstance(caught.exception, ImportError)
            self.assertEqual(caught.exception.code, "backend")
            self.assertEqual(xj.parse("<a/>"), {"a": None})
        finally:
            xj._native = saved
        done = subprocess.run([sys.executable, "-m", "expatjson", "-", "--backend", "python", "--max-depth", "1",
                               "--lang", "en"], input=b"<a><b/></a>", capture_output=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn(b"deeper", done.stderr)

    def test_language(self):
        with self.assertRaises(xj.ExpatJsonError) as caught:
            xj.parse("<a>")
        error = caught.exception
        if os.environ.get("EXPATJSON_LANG", "ja") == "ja":
            self.assertIn("行", str(error))       # 初期設定は日本語
        try:
            xj.set_language("en")
            self.assertIn("line", str(error))
        finally:
            xj.set_language("ja")


class AgreementTest(unittest.TestCase):
    """Random documents and random damage: both parsers must give the same result or the same error."""

    def outcome(self, data, backend):
        try:
            return ("ok", xj.parse(data, backend=backend))
        except xj.ExpatJsonError as error:
            return (type(error).__name__, error.code, error.line, error.column)

    @unittest.skipUnless("native" in BACKENDS, "native module not built")
    def test_random_documents(self):
        rng = random.Random(1)

        def element(depth):
            name = rng.choice(["a", "b", "項目", "n:c"])
            attributes = "".join(f' k{i}="{rng.choice(["", "v", "&amp;", "値"])}"' for i in range(rng.randrange(3)))
            children = "".join(rng.choice(["text", " ", "&lt;", "<![CDATA[x]]>", "<!--c-->", "\n"])
                               if depth > 4 or rng.random() < 0.5 else element(depth + 1)
                               for _ in range(rng.randrange(5)))
            return f"<{name}{attributes}>{children}</{name}>"
        for number in range(3000):
            data = element(0).encode()
            if number % 2:
                cut = rng.randrange(len(data))
                data = data[:cut] + rng.choice([b"", b"<", b">", b"&", b"\x00", b'"', b"</a>"]) + \
                    data[cut + rng.randrange(3):]
            with self.subTest(number=number, data=data):
                self.assertEqual(self.outcome(data, "native"), self.outcome(data, "python"))

    def test_native_required_when_requested(self):
        if os.environ.get("EXPATJSON_REQUIRE_NATIVE") == "1":
            self.assertEqual(xj.backend(), "native")


if __name__ == "__main__":
    unittest.main()
