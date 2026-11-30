# 使い方

```python
# ファイル、gzip、Base64 でエンコードした gzip
doc = expatjson.parse_file("data.xml")
doc = expatjson.parse_gzip(payload)
doc = expatjson.parse_gzip_base64(text)

# 上限の変更（信頼できる入力に限る）
doc = expatjson.parse(xml, max_size=50 * 1024 * 1024, max_depth=500)

# 件数を気にせずループする
for tag in expatjson.as_list(expatjson.get_path(doc, "book", "tag")):
    print(tag)

# 整形した JSON を出力
print(expatjson.to_json(xml, indent=2))
```

コマンドラインからも実行できます。

```bash
expatjson data.xml --indent 2 -o data.json
cat data.xml | python -m expatjson -
```

## パーサーの指定

`backend` 引数で、使うパーサーを選べます。`to_json`、`parse_file`、`parse_gzip` でも指定できます。

| 値 | 動作 |
|---|---|
| `"auto"`（既定） | C++ 拡張があれば使い、なければ Python 実装を使う |
| `"native"` | 必ず C++ 拡張を使う。読み込めない場合は `BackendUnavailableError` |
| `"python"` | 必ず Python 実装を使う |

意図せず Python 実装で動くのを避けたいときは `"native"`、挙動を比べたいときや問題を切り分けたいときは
`"python"` を指定してください。

```python
doc = expatjson.parse("<a>1</a>", backend="python")

try:
    doc = expatjson.parse("<a>1</a>", backend="native")
except expatjson.BackendUnavailableError as error:
    print(error, error.hint())
```

```bash
expatjson data.xml --backend native              # C++ 拡張を使う
expatjson data.xml --backend python              # Python 実装を使う
EXPATJSON_BACKEND=python python your_app.py      # アプリ全体で C++ 拡張を読み込まない
```
