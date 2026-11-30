# API リファレンス

すべて `import expatjson` で使えます。

## 変換する関数

### parse

```python
parse(xml, *, max_size=20 * 1024 * 1024, max_depth=200, backend="auto") -> dict
```

XML を `dict` に変換します。

| 引数 | 型 | 説明 |
|---|---|---|
| `xml` | `str` / `bytes` / `bytearray` / `memoryview` | XML 文書の全体 |
| `max_size` | `int` | 入力サイズの上限（バイト） |
| `max_depth` | `int` | 要素の階層の上限（1 以上） |
| `backend` | `str` | `"auto"`、`"native"`、`"python"` |

**戻り値**：ルート要素の名前をキーにした `dict`。値は `dict`、`list`、`str`、`None` のいずれかです。

**例外**：[`ExpatJsonError`](errors.md) の派生クラス。引数の値が不正な場合は `ValueError`。

### to_json

```python
to_json(xml, *, indent=None, ensure_ascii=False, **options) -> str
```

JSON 文字列に変換します。`indent` を指定しない場合は、空白を入れずに出力します。`options` は `parse` に渡します。

### parse_file

```python
parse_file(path, **options) -> dict
```

ファイルを読み込んで変換します。読み込むのは `max_size` までです。読めない場合は `FileReadError` です。

### parse_gzip

```python
parse_gzip(data, **options) -> dict
```

gzip を展開して変換します。展開後のサイズも `max_size` で制限します。壊れている場合は `CompressionError` です。

### parse_gzip_base64

```python
parse_gzip_base64(data, **options) -> dict
```

Base64 をデコードしてから `parse_gzip` を実行します。

## 補助の関数

### as_list

```python
as_list(value) -> list
```

`None` は空のリスト、リストはそのまま、それ以外は 1 件のリストにします。

### get_path

```python
get_path(document, *keys, default=None)
```

`dict` のキーとリストの添字を順にたどります。途中で見つからなければ `default` を返します。

### backend

```python
backend() -> str
```

`backend="auto"` で使われるパーサー（`"native"` または `"python"`）を返します。

### set_language

```python
set_language(language) -> None
```

エラーメッセージの言語を `"ja"`（既定）か `"en"` にします。プロセス全体に反映されます。

## 定数

| 名前 | 値 |
|---|---|
| `DEFAULT_MAX_SIZE` | `20971520`（20 MiB） |
| `DEFAULT_MAX_DEPTH` | `200` |
| `__version__` | ライブラリのバージョン |

## 例外クラス

例外の一覧と属性は、[エラー処理](errors.md) を参照してください。

## 環境変数

| 環境変数 | 効果 |
|---|---|
| `EXPATJSON_BACKEND=python` | C++ 拡張を読み込まない |
| `EXPATJSON_LANG=en` | エラーメッセージを英語にする |
| `EXPATJSON_PURE=1` | C++ 拡張をビルドしない |
| `EXPATJSON_REQUIRE_NATIVE=1` | C++ 拡張のビルドに失敗したらエラーにする |
