# expatjson

[English README](README.en.md)

XML を Python の `dict` や JSON に変換します。速く、初期設定で安全で、**Python があれば動きます**。

- 追加の部品は不要です。標準ライブラリの Expat を使います。
- ビルド済みの wheel には高速版（ネイティブ）が入っていて、自動で使います。コンパイラは要りません。
  高速版がない環境では Python 版が動き、同じ結果になります。
- DOCTYPE と実体の宣言は拒否します。大きさと入れ子の深さに上限があります。
- エラーには、行・列・エラーコード・直し方が付きます。日本語と英語を選べます。

## 入れ方

| 方法 | コマンド | 高速版 |
|---|---|---|
| [Releases](https://github.com/solitary-coffee/expatjson/releases) の wheel | `pip install ダウンロードした.whl` | 入っています。ほかに何も要りません |
| GitHub から | `pip install git+https://github.com/solitary-coffee/expatjson.git` | C++ コンパイラがあれば作ります。なければ Python 版です |
| PyPI から（公開後） | `pip install expatjson` | 下の環境では入っています |

### ビルド済みの高速版が使える環境

| OS | CPU | Python |
|---|---|---|
| Windows | x86-64、ARM64（3.11 以降） | 3.9〜3.14 |
| Linux（glibc・musl） | x86-64、ARM64 | 3.9〜3.14 |
| macOS | Intel、Apple シリコン | 3.9〜3.14 |

wheel は [Wheels の CI](https://github.com/solitary-coffee/expatjson/actions/workflows/wheels.yml) で作って試験します。配布している正確な
ファイルは、各リリースを確認してください。ほかの環境では、自動で Python 版を使います。

### 高速版を使えるようにする手順

1. 環境を調べる：`python -c "import platform,sys; print(sys.version, platform.system(), platform.machine())"`
2. 合う wheel をダウンロードする。ファイル名に Python の版（`cp312`）と環境（`win_amd64`、
   `manylinux..._x86_64`、`macosx_..._arm64`）が入っています。
3. `python -m pip install ./expatjson-<版>-<環境>.whl`
4. 確認する：`python -c "import expatjson; print(expatjson.backend())"` が `native` なら高速版です。

`python` と表示された場合は、合うビルド済み版がありません。自分で作る場合は、C++ コンパイラを入れてから
入れ直します。

| OS | コンパイラ |
|---|---|
| Windows | [Build Tools for Visual Studio](https://visualstudio.microsoft.com/ja/visual-cpp-build-tools/) の「C++ によるデスクトップ開発」 |
| Debian / Ubuntu | `sudo apt install build-essential python3-dev` |
| Fedora / RHEL | `sudo dnf install gcc-c++ python3-devel` |
| macOS | `xcode-select --install` |

```
EXPATJSON_REQUIRE_NATIVE=1 pip install --no-cache-dir --force-reinstall git+https://github.com/solitary-coffee/expatjson.git
```

（PowerShell では、`pip install` の前に `$env:EXPATJSON_REQUIRE_NATIVE="1"` を実行します。）この指定があると、
作れない場合は黙って Python 版にせず、コンパイラのエラーを表示して失敗します。

## 使い方

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>珈琲</title><tag>a</tag><tag>b</tag></book>')
# {'book': {'@id': '1', 'title': '珈琲', 'tag': ['a', 'b']}}

expatjson.to_json("<a><b>1</b></a>")          # '{"a":{"b":"1"}}'
expatjson.parse_file("data.xml")
expatjson.parse_gzip(payload)
expatjson.as_list(expatjson.get_path(doc, "book", "tag"))
expatjson.backend()                            # 'native' か 'python'
```

コマンドライン:

```
python -m expatjson data.xml --indent 2 -o data.json
```

## 結果の形

| XML | 結果 |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

値はすべて文字列です。前後の空白は取り除きます。コメントと処理命令は読み飛ばします。名前空間の接頭辞は
書かれたとおりに残します。文字と子要素の前後の順序は残りません。

## エラー

すべて `ExpatJsonError` で、`ValueError` としても捕まえられます。

エラーの説明は日本語が初期設定です。英語にするには、`expatjson.set_language("en")` か環境変数
`EXPATJSON_LANG=en` を使います。

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)           # 開始タグと終了タグが一致しません（2 行 … 文字目）
    print(error.hint())
    error.code             # 'mismatched_tag'
    error.to_dict()        # 文書の中身を含まないので、そのまま記録できます
    error.snippet          # 位置の前後の短い抜粋
```

| 例外 | `code` | 原因 |
|---|---|---|
| `XMLSyntaxError` | `empty`、`syntax`、`mismatched_tag`、`unclosed`、`duplicate_attribute`、`undefined_entity`、`junk_after_document`、`invalid_character`、`misplaced_declaration` | XML の書き方の誤り |
| `EncodingError` | `encoding` | 文字コードが不明、または一致しない |
| `SizeLimitError` | `size` | `max_size`（初期値 20 MiB）より大きい |
| `DepthLimitError` | `depth` | `max_depth`（初期値 200）より深い |
| `ForbiddenXMLError` | `forbidden` | DOCTYPE や実体の宣言がある |
| `InputTypeError`（`TypeError` でもある） | `input_type` | `str` でもバイト列でもない |
| `CompressionError` | `compression` | gzip や Base64 が壊れている |
| `FileReadError`（`OSError` でもある） | `file` | ファイルを読めない |

高速版と Python 版は、組み込まれている Expat の版が違うことがあります。特殊な壊れ方をした入力では、
エラーの種類や列が少し違う場合があります。

## 環境変数

| 名前 | 効果 |
|---|---|
| `EXPATJSON_BACKEND=python` | 高速版を読み込まない |
| `EXPATJSON_LANG=en` | エラーの説明を英語にする |
| `EXPATJSON_PURE=1` | 高速版を作らずにビルドする |
| `EXPATJSON_REQUIRE_NATIVE=1` | 高速版を作れないときはビルドを失敗にする |

## 速さ

`python bench/bench.py` で、お使いの環境の値を確かめられます。結果は文書と環境で変わります。

Windows 10・Python 3.11 での実測です（生成した文書、7 回の中央値、同じ PC で別の処理も動いている状態）。

| 解析する部品 | 1.5 KiB | 149 KiB | 3 MiB |
|---|---|---|---|
| expatjson (native) | 0.18 ms | 11.2 ms | 264 ms |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## お問い合わせ

質問や不具合の報告は [GitHub の Issues](https://github.com/solitary-coffee/expatjson/issues) か、<kikukazu.kk0226@gmail.com> へお願いします。
脆弱性は非公開で報告してください（[SECURITY.md](SECURITY.md)）。機密の文書は送らないでください。

## ライセンス

MIT © 孤独のコーヒー。[Expat](https://libexpat.github.io/)（MIT）を同梱しています（`third_party/expat/COPYING`）。
高速版は [pybind11](https://github.com/pybind/pybind11)（BSD-3-Clause）で作っています。
