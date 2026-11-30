# expatjson

[![PyPI](https://img.shields.io/pypi/v/expatjson.svg)](https://pypi.org/project/expatjson/)
[![Python](https://img.shields.io/pypi/pyversions/expatjson.svg)](https://pypi.org/project/expatjson/)
[![Wheel](https://img.shields.io/pypi/wheel/expatjson.svg)](https://pypi.org/project/expatjson/#files)
[![CI](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml/badge.svg)](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE)

**XML を Python の `dict` / JSON に変換する、速くて安全なライブラリです。**
追加の依存はなく、ビルド済みの高速版（C++）が入るので、コンパイラは要りません。

日本語 | [English](https://github.com/solitary-coffee/expatjson/blob/main/README.en.md)

```bash
pip install expatjson
```

## 目次

- [特長](#特長)
- [インストール](#インストール)
- [クイックスタート](#クイックスタート)
- [使い方](#使い方)
- [変換の規則](#変換の規則)
- [エラー処理](#エラー処理)
- [API リファレンス](#api-リファレンス)
- [パフォーマンス](#パフォーマンス)
- [開発に参加する](#開発に参加する)
- [お問い合わせ](#お問い合わせ)
- [ライセンス](#ライセンス)

## 特長

- 🚀 **速い**：ネイティブの高速版を自動で使います。
- 📦 **依存なし**：標準ライブラリの Expat だけで動きます。高速版がない環境でも同じ結果になります。
- 🛡️ **初期設定で安全**：DTD と実体の宣言を拒否し、大きさと入れ子の深さに上限があります。
- 🧭 **分かりやすいエラー**：行・列・エラーコード・直し方を、日本語（初期設定）か英語で表示します。
- 🔁 **なじみのある形**：属性は `@名前`、テキストは `#text`、同じ要素の繰り返しはリストになります。

## インストール

```bash
pip install expatjson
```

Python 3.9 以降に対応しています。次の環境では、ビルド済みの高速版が自動で入ります。

| OS | CPU | Python |
|---|---|---|
| Windows | x86-64、ARM64（3.11 以降） | 3.9〜3.14 |
| Linux（glibc・musl） | x86-64、ARM64 | 3.9〜3.14 |
| macOS | Intel、Apple シリコン | 3.9〜3.14 |

高速版が使われているかを確認します。

```bash
python -c "import expatjson; print(expatjson.backend())"   # native なら高速版
```

<details>
<summary><code>python</code> と表示される場合（高速版を自分で作る）</summary>

上の表にない環境では、Python 版で動きます。高速版を作るには、C++ コンパイラを入れてから入れ直します。

| OS | コンパイラ |
|---|---|
| Windows | [Build Tools for Visual Studio](https://visualstudio.microsoft.com/ja/visual-cpp-build-tools/) の「C++ によるデスクトップ開発」 |
| Debian / Ubuntu | `sudo apt install build-essential python3-dev` |
| Fedora / RHEL | `sudo dnf install gcc-c++ python3-devel` |
| macOS | `xcode-select --install` |

```bash
EXPATJSON_REQUIRE_NATIVE=1 pip install --no-cache-dir --force-reinstall --no-binary expatjson expatjson
```

PowerShell では、先に `$env:EXPATJSON_REQUIRE_NATIVE="1"` を実行します。この指定があると、作れない場合は
黙って Python 版にせず、コンパイラのエラーを表示して失敗します。

</details>

<details>
<summary>PyPI を使わずに入れる</summary>

```bash
# GitHub の最新版（コンパイラがなければ Python 版）
pip install git+https://github.com/solitary-coffee/expatjson.git

# ダウンロードした wheel
pip install ./expatjson-<版>-<環境>.whl
```

</details>

## クイックスタート

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>珈琲</title><tag>a</tag><tag>b</tag></book>')
print(doc)
# {'book': {'@id': '1', 'title': '珈琲', 'tag': ['a', 'b']}}

print(expatjson.to_json('<a><b>1</b></a>'))
# {"a":{"b":"1"}}
```

## 使い方

```python
# ファイル、gzip、Base64 + gzip
doc = expatjson.parse_file("data.xml")
doc = expatjson.parse_gzip(payload)
doc = expatjson.parse_gzip_base64(text)

# 上限を変える（信頼できる入力だけ）
doc = expatjson.parse(xml, max_size=50 * 1024 * 1024, max_depth=500)

# 要素が 1 つでも複数でも、同じ書き方で扱う
for tag in expatjson.as_list(expatjson.get_path(doc, "book", "tag")):
    print(tag)

# 整形した JSON
print(expatjson.to_json(xml, indent=2))
```

コマンドラインでも使えます。

```bash
expatjson data.xml --indent 2 -o data.json
cat data.xml | python -m expatjson -
```

## 変換の規則

| XML | 結果 |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1"/>` | `{"a": {"@x": "1"}}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

- 値はすべて文字列です。数値や真偽値への変換はしません。
- 前後の空白は取り除きます。コメントと処理命令は読み飛ばします。
- 名前空間の接頭辞は、書かれたとおりに残します。
- テキストと子要素の前後の順序は残りません。

## エラー処理

すべてのエラーは `ExpatJsonError` で、`ValueError` としても捕まえられます。

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)            # 開始タグと終了タグが一致しません（2 行 … 文字目）
    print(error.hint())     # 直し方
    print(error.code)       # mismatched_tag
    print(error.line, error.column, error.byte_offset)
    print(error.to_dict())  # 文書の中身を含まないので、そのまま記録できます
    print(error.snippet)    # 位置の前後の短い抜粋
```

英語にするには、`expatjson.set_language("en")`、環境変数 `EXPATJSON_LANG=en`、コマンドの `--lang en` の
どれかを使います。

| 例外 | `code` | 原因 |
|---|---|---|
| `XMLSyntaxError` | `empty` `syntax` `mismatched_tag` `unclosed` `duplicate_attribute` `undefined_entity` `junk_after_document` `invalid_character` `misplaced_declaration` | XML の書き方の誤り |
| `EncodingError` | `encoding` | 文字コードが不明、または一致しない |
| `SizeLimitError` | `size` | `max_size`（初期値 20 MiB）より大きい |
| `DepthLimitError` | `depth` | `max_depth`（初期値 200）より深い |
| `ForbiddenXMLError` | `forbidden` | DOCTYPE や実体の宣言がある |
| `InputTypeError`（`TypeError` でもある） | `input_type` | `str` でもバイト列でもない |
| `CompressionError` | `compression` | gzip や Base64 が壊れている |
| `FileReadError`（`OSError` でもある） | `file` | ファイルを読めない |

高速版と Python 版は、組み込まれている Expat の版が違うことがあります。特殊な壊れ方をした入力では、
エラーの種類や列が少し違う場合があります。

## API リファレンス

| 関数 | 説明 |
|---|---|
| `parse(xml, *, max_size, max_depth, backend="auto")` | `str` / `bytes` / `bytearray` / `memoryview` を `dict` にする |
| `to_json(xml, *, indent=None, ensure_ascii=False, ...)` | JSON 文字列にする |
| `parse_file(path, ...)` | ファイルを読んで変換する |
| `parse_gzip(data, ...)` | gzip を展開して変換する（展開後の大きさも `max_size` まで） |
| `parse_gzip_base64(data, ...)` | Base64 を戻してから `parse_gzip` と同じ処理 |
| `backend()` | 自動で使う解析部分（`"native"` か `"python"`） |
| `as_list(value)` | `None` は空のリスト、単独の値は 1 件のリストにする |
| `get_path(doc, *keys, default=None)` | 入れ子を安全にたどる |
| `set_language("ja" / "en")` | エラーの表示の言語 |

| 環境変数 | 効果 |
|---|---|
| `EXPATJSON_BACKEND=python` | 高速版を読み込まない |
| `EXPATJSON_LANG=en` | エラーの説明を英語にする |
| `EXPATJSON_PURE=1` | 高速版を作らずにビルドする |
| `EXPATJSON_REQUIRE_NATIVE=1` | 高速版を作れないときはビルドを失敗にする |

## パフォーマンス

Windows 10・Python 3.11 での実測です（生成した文書、7 回の中央値、同じ PC で別の処理も動いている状態）。
結果は文書と環境で変わります。`python bench/bench.py` で確かめられます。

| 解析する部品 | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## 開発に参加する

不具合の報告や提案は [Issues](https://github.com/solitary-coffee/expatjson/issues) へお願いします。

```bash
git clone https://github.com/solitary-coffee/expatjson.git
cd expatjson
pip install -e .
python -m unittest discover -s tests -v
```

変更の記録は [CHANGELOG](https://github.com/solitary-coffee/expatjson/blob/main/CHANGELOG.md)、脆弱性の報告は
[SECURITY](https://github.com/solitary-coffee/expatjson/blob/main/SECURITY.md) をご覧ください。

## お問い合わせ

質問や不具合の報告は [GitHub の Issues](https://github.com/solitary-coffee/expatjson/issues) か、<kikukazu.kk0226@gmail.com> へお願いします。
脆弱性は非公開で報告してください。機密の文書は送らないでください。

## ライセンス

[MIT License](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE) © 孤独のコーヒー

[Expat](https://libexpat.github.io/)（MIT）を同梱しています（`third_party/expat/COPYING`）。
高速版は [pybind11](https://github.com/pybind/pybind11)（BSD-3-Clause）で作っています。
