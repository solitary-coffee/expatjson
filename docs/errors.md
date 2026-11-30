# エラー処理

解析に失敗すると、`ExpatJsonError`（`ValueError` のサブクラス）またはその派生クラスが送出されます。

## 例外の階層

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

引数の値が不正な場合（`backend="x"`、`max_depth=0`、`set_language("x")`）は、通常の `ValueError` です。

## 原因ごとの処理

`except` は、派生クラスから先に書いてください。

```python
def load(data):
    try:
        return expatjson.parse(data)
    except expatjson.EncodingError as error:
        print("文字コードのエラー:", error)
    except expatjson.XMLSyntaxError as error:
        print("構文エラー:", error.code, error.line, error.column)
    except (expatjson.SizeLimitError, expatjson.DepthLimitError) as error:
        print("上限超過:", error)
    except expatjson.ForbiddenXMLError as error:
        print("禁止されている宣言:", error)
    except expatjson.ExpatJsonError as error:
        print("その他のエラー:", error, error.hint())
    return None

load("<a><b></a>")
load("<!DOCTYPE a><a/>")
```

## エラーオブジェクトの内容

```python
try:
    expatjson.parse("<a>\n  <b></c>\n</a>")
except expatjson.ExpatJsonError as error:
    print(error)              # 開始タグと終了タグが対応していません（2 行目 8 文字目）
    print(error.hint())       # タグは、開いた順と逆の順に閉じてください。
    print(error.code)         # mismatched_tag
    print(error.line)         # 2
    print(error.column)       # 8
    print(error.byte_offset)  # 11
    print(error.snippet)      # エラー位置の前後の抜粋
    print(error.message("en"))
    print(error.to_dict())
```

| 属性・メソッド | 内容 |
|---|---|
| `code` | エラーの種類を表す文字列。条件分岐にはメッセージではなくこの値を使ってください |
| `line` / `column` | 行番号と列番号（1 始まり）。位置がない場合は `None` |
| `byte_offset` | 先頭からのバイト位置（0 始まり）。位置がない場合は `None` |
| `snippet` | エラー位置の前後（最大 60 バイト）。位置がない場合は `None` |
| `detail` | 補足情報（上限値、文字コード名、型名など） |
| `message(lang)` | 位置を含むエラーメッセージ（`"ja"` または `"en"`） |
| `hint(lang)` | 対処方法 |
| `to_dict(lang, include_snippet=False)` | ログや API レスポンス向けの `dict` |

## エラーコード一覧

| `code` | 例外 | 発生する例 | 対処 |
|---|---|---|---|
| `empty` | `XMLSyntaxError` | 空の文字列 | 入力が空でないか確認する |
| `unclosed` | `XMLSyntaxError` | `<a>`（閉じる前に終わる） | 最後まで読み込めているか確認する |
| `mismatched_tag` | `XMLSyntaxError` | `<a><b></a></b>` | 開いた順と逆の順に閉じる |
| `duplicate_attribute` | `XMLSyntaxError` | `<a x="1" x="2"/>` | 重複した属性を削除する |
| `undefined_entity` | `XMLSyntaxError` | `<a>&nbsp;</a>` | 定義済みの実体参照か数値文字参照を使う |
| `junk_after_document` | `XMLSyntaxError` | `<a/><b/>` | ルート要素を 1 つにする |
| `invalid_character` | `XMLSyntaxError` | 制御文字や NUL を含む | 該当の文字を取り除く |
| `misplaced_declaration` | `XMLSyntaxError` | `<?xml` の前に空白がある | 先頭の空白を削除する |
| `syntax` | `XMLSyntaxError` | 上記以外の構文の誤り | `<`、`&`、引用符を確認する |
| `encoding` | `EncodingError` | 存在しない文字コード名を宣言している | UTF-8 にするか、`str` に変換して渡す |
| `size` | `SizeLimitError` | `max_size` を超えている | 信頼できる入力なら上限を上げる |
| `depth` | `DepthLimitError` | 階層が `max_depth` を超えている | 信頼できる入力なら上限を上げる |
| `forbidden` | `ForbiddenXMLError` | `<!DOCTYPE …>` や実体宣言がある | DTD を削除する（許可する設定はありません） |
| `input_type` | `InputTypeError` | `parse(None)` | `str` かバイト列を渡す |
| `compression` | `CompressionError` | 壊れた gzip や Base64 | データを最後まで受信できているか確認する |
| `file` | `FileReadError` | 存在しないファイル | パスと権限を確認する |
| `backend` | `BackendUnavailableError` | C++ 拡張がない環境で `backend="native"` | 再インストールするか `"auto"` にする |

## ログへの出力

`str(error)` と `to_dict()` に XML の内容は含まれません。`snippet` には内容の一部が含まれるため、個人情報などを
扱う場合はログに出さないでください。

```python
import json
import logging

try:
    expatjson.parse("<a>")
except expatjson.ExpatJsonError as error:
    logging.warning(json.dumps(error.to_dict(), ensure_ascii=False))
```

## メッセージの言語

既定は日本語です。英語にするには、`expatjson.set_language("en")`、環境変数 `EXPATJSON_LANG=en`、
コマンドラインの `--lang en` のいずれかを指定します。

C++ 拡張と Python 実装では、使う Expat のバージョンが異なる場合があります。そのため、一部の不正な入力では
`code` や列番号が一致しないことがあります。
