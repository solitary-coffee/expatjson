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
- [パフォーマンス](#パフォーマンス)
- [インストール](#インストール)
- [クイックスタート](#クイックスタート)
- [使い方](#使い方)
- [解析する版の指定](#解析する版の指定)
- [変換の規則](#変換の規則)
- [単独の値かリストか](#単独の値かリストか)
- [エラー処理](#エラー処理)
- [API リファレンス](#api-リファレンス)
- [開発に参加する](#開発に参加する)
- [お問い合わせ](#お問い合わせ)
- [ライセンス](#ライセンス)

## 特長

- **速い**：ネイティブの高速版を自動で使います。
- **依存なし**：標準ライブラリの Expat だけで動きます。高速版がない環境でも同じ結果になります。
- **初期設定で安全**：DTD と実体の宣言を拒否し、大きさと入れ子の深さに上限があります。
- **分かりやすいエラー**：行・列・エラーコード・直し方を、日本語（初期設定）か英語で表示します。
- **なじみのある形**：属性は `@名前`、テキストは `#text`、同じ要素の繰り返しはリストになります。

## パフォーマンス

Windows 10・Python 3.11 での実測です（生成した文書、7 回の中央値）。結果は文書と環境で変わります。
`python bench/bench.py` で確かめられます。

| 解析する部品 | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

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

## 解析する版の指定

引数 `backend` で、解析に使う版を指定できます。`to_json`、`parse_file`、`parse_gzip` でも同じ引数が使えます。

| 指定 | 動き | 向いている場面 |
|---|---|---|
| `backend="auto"`（初期値） | 高速版があれば使い、なければ Python 版 | 通常の利用 |
| `backend="native"` | **高速版を強制**。使えない場合は `BackendUnavailableError` | 速さが必須で、気付かずに遅くなると困る場合 |
| `backend="python"` | **Python 版を強制** | 動きの比較、問題の切り分け |

```python
doc = expatjson.parse("<a>1</a>", backend="python")

try:
    doc = expatjson.parse("<a>1</a>", backend="native")
except expatjson.BackendUnavailableError as error:
    print(error, error.hint())
```

```bash
expatjson data.xml --backend native              # 高速版を強制
expatjson data.xml --backend python              # Python 版を強制
EXPATJSON_BACKEND=python python your_app.py      # 高速版を読み込まない（アプリ全体）
```

## 変換の規則

| XML | 結果 |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1"/>` | `{"a": {"@x": "1"}}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b></a>` | `{"a": {"b": "1"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

- 値はすべて文字列です。数値や真偽値への変換はしません。
- 前後の空白は取り除きます。コメントと処理命令は読み飛ばします。
- 名前空間の接頭辞は、書かれたとおりに残します。
- テキストと子要素の前後の順序は残りません。

## 単独の値かリストか

同じ親の下に**同じ名前の要素が 1 つだけなら単独の値**、**2 つ以上ならリスト**になります。同じ種類の文書でも、
件数によって形が変わる点に注意してください。

```python
one = expatjson.parse("<list><item>A</item></list>")
print(one)
# {'list': {'item': 'A'}}                       1 つ → 文字列

two = expatjson.parse("<list><item>A</item><item>B</item></list>")
print(two)
# {'list': {'item': ['A', 'B']}}                2 つ以上 → リスト

none = expatjson.parse("<list/>")
print(none)
# {'list': None}                                0 個 → 要素そのものが無い
```

属性や子を持つ要素も同じです。

```python
print(expatjson.parse('<list><item id="1">A</item></list>'))
# {'list': {'item': {'@id': '1', '#text': 'A'}}}

print(expatjson.parse('<list><item id="1">A</item><item id="2">B</item></list>'))
# {'list': {'item': [{'@id': '1', '#text': 'A'}, {'@id': '2', '#text': 'B'}]}}
```

離れて書かれていても、同じ名前ならまとめて 1 つのリストになります（順序は保たれます）。

```python
print(expatjson.parse("<r><a>1</a><b>x</b><a>2</a></r>"))
# {'r': {'a': ['1', '2'], 'b': 'x'}}
```

### 件数に関係なく同じ書き方で扱う

`as_list` を使うと、0 個・1 個・複数のどれでもリストとして扱えます。`get_path` は、途中の要素が無くても
`KeyError` になりません。

```python
for xml in ("<list/>", "<list><item>A</item></list>", "<list><item>A</item><item>B</item></list>"):
    doc = expatjson.parse(xml)
    items = expatjson.as_list(expatjson.get_path(doc, "list", "item"))
    print(items)
# []
# ['A']
# ['A', 'B']
```

## エラー処理

解析の失敗は、すべて `ExpatJsonError` の仲間です。`ValueError` としても捕まえられます。

### 例外の階層

```text
ValueError
└── ExpatJsonError
    ├── XMLSyntaxError
    │   └── EncodingError
    ├── SizeLimitError
    ├── DepthLimitError
    ├── ForbiddenXMLError
    ├── InputTypeError            (TypeError でもある)
    ├── CompressionError
    ├── FileReadError             (OSError でもある)
    └── BackendUnavailableError   (ImportError でもある)
```

引数の指定の誤り（`backend="x"`、`max_depth=0`、`set_language("x")`）は、通常の `ValueError` です。

### 原因ごとに分けて処理する

細かい例外を先に書きます。

```python
def load(data):
    try:
        return expatjson.parse(data)
    except expatjson.EncodingError as error:
        print("文字コードの問題:", error)
    except expatjson.XMLSyntaxError as error:
        print("XML の誤り:", error.code, error.line, error.column)
    except (expatjson.SizeLimitError, expatjson.DepthLimitError) as error:
        print("上限を超えました:", error)
    except expatjson.ForbiddenXMLError as error:
        print("使えない宣言があります:", error)
    except expatjson.ExpatJsonError as error:
        print("その他:", error, error.hint())
    return None

load("<a><b></a>")
load("<!DOCTYPE a><a/>")
```

### エラーが持つ情報

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)              # 開始タグと終了タグが一致しません（2 行 8 文字目）
    print(error.hint())       # 要素は開いた順と逆の順で閉じてください。
    print(error.code)         # mismatched_tag
    print(error.line)         # 2
    print(error.column)       # 8
    print(error.byte_offset)  # 11
    print(error.snippet)      # 位置の前後の短い抜粋
    print(error.message("en"))
    print(error.to_dict())
```

| 属性・メソッド | 内容 |
|---|---|
| `code` | 原因を表す短い名前。条件分岐に使えます（説明文は変わることがあります） |
| `line` / `column` | 行と列（1 から）。位置が分からないエラーでは `None` |
| `byte_offset` | 解析したバイト列の先頭からの位置（0 から）。分からない場合は `None` |
| `snippet` | 位置の前後の抜粋（最大 60 バイト）。分からない場合は `None` |
| `detail` | 追加の情報（上限の値、文字コード名、型の名前など） |
| `message(lang)` | 位置を含む説明。`"ja"` か `"en"` |
| `hint(lang)` | 直し方 |
| `to_dict(lang, include_snippet=False)` | 記録や API の応答に使える `dict` |

### エラーコード一覧

| `code` | 例外 | 起きる例 | 直し方 |
|---|---|---|---|
| `empty` | `XMLSyntaxError` | 空の文字列 | 文書の全体を渡す |
| `unclosed` | `XMLSyntaxError` | `<a>`（途中で終わる） | 読み込みや受信が完了したか確かめる |
| `mismatched_tag` | `XMLSyntaxError` | `<a><b></a></b>` | 開いた順と逆の順で閉じる |
| `duplicate_attribute` | `XMLSyntaxError` | `<a x="1" x="2"/>` | 同じ属性は 1 つにする |
| `undefined_entity` | `XMLSyntaxError` | `<a>&nbsp;</a>` | `&amp;` などの定義済みの参照か数値参照を使う |
| `junk_after_document` | `XMLSyntaxError` | `<a/><b/>` | ルート要素を 1 つにする |
| `invalid_character` | `XMLSyntaxError` | 制御文字や NUL を含む | 使えない文字を取り除く |
| `misplaced_declaration` | `XMLSyntaxError` | `<?xml` の前に空白がある | 先頭の空白を取り除く |
| `syntax` | `XMLSyntaxError` | その他の書き方の誤り | 位置の近くの `<`、`&`、引用符を確かめる |
| `encoding` | `EncodingError` | 存在しない文字コード名の宣言 | UTF-8 にするか、`str` に変換して渡す |
| `size` | `SizeLimitError` | `max_size` を超える | 信頼できる入力に限り上限を増やす |
| `depth` | `DepthLimitError` | `max_depth` を超える入れ子 | 信頼できる入力に限り上限を増やす |
| `forbidden` | `ForbiddenXMLError` | `<!DOCTYPE …>`、実体の宣言 | DTD を取り除く（解除する設定はありません） |
| `input_type` | `InputTypeError` | `parse(None)` | `str` かバイト列を渡す |
| `compression` | `CompressionError` | 壊れた gzip や Base64 | 圧縮データの全体を受け取れたか確かめる |
| `file` | `FileReadError` | 存在しないファイル | 場所と権限を確かめる |
| `backend` | `BackendUnavailableError` | 高速版がないのに `backend="native"` | 高速版を入れ直すか `"auto"` にする |

### 記録（ログ）に残すとき

`str(error)` と `to_dict()` には、文書の中身が入りません。`snippet` には文書の一部が入るので、個人情報などを
扱う場合は記録しないでください。

```python
import json
import logging

try:
    expatjson.parse("<a>")
except expatjson.ExpatJsonError as error:
    logging.warning(json.dumps(error.to_dict(), ensure_ascii=False))
```

### 表示の言語

日本語が初期設定です。英語にするには、`expatjson.set_language("en")`、環境変数 `EXPATJSON_LANG=en`、
コマンドの `--lang en` のどれかを使います。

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

`max_size`（初期値 20 MiB）、`max_depth`（初期値 200）、`backend` は、変換するどの関数でも指定できます。

| 環境変数 | 効果 |
|---|---|
| `EXPATJSON_BACKEND=python` | 高速版を読み込まない |
| `EXPATJSON_LANG=en` | エラーの説明を英語にする |
| `EXPATJSON_PURE=1` | 高速版を作らずにビルドする |
| `EXPATJSON_REQUIRE_NATIVE=1` | 高速版を作れないときはビルドを失敗にする |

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
