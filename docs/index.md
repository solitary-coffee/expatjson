# expatjson

[![PyPI](https://img.shields.io/pypi/v/expatjson.svg?logo=pypi&logoColor=white)](https://pypi.org/project/expatjson/)
[![Downloads](https://img.shields.io/pypi/dm/expatjson?logo=pypi&logoColor=white)](https://pypistats.org/packages/expatjson)
[![Python](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](https://pypi.org/project/expatjson/#files)
[![OS](https://img.shields.io/badge/os-Windows%20%7C%20Linux%20%7C%20macOS-555555)](https://pypi.org/project/expatjson/#files)
[![Arch](https://img.shields.io/badge/arch-x86--64%20%7C%20ARM64-555555)](https://pypi.org/project/expatjson/#files)
[![Wheel](https://img.shields.io/pypi/wheel/expatjson.svg?logo=pypi&logoColor=white)](https://pypi.org/project/expatjson/#files)
[![CI](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml/badge.svg)](https://github.com/solitary-coffee/expatjson/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE)

XML を Python の `dict` や JSON に変換するライブラリです。パーサーには Expat を使っています。
追加の依存パッケージはありません。ビルド済みの wheel には C++ 拡張が含まれるため、コンパイラも不要です。


```bash
pip install expatjson
```

## 特長

- C++ 拡張があれば自動で使います。ない環境では Python 実装が動きます。
- 標準ライブラリだけで動作します。
- DTD と実体宣言は受け付けません。入力サイズと階層にも上限があります。
- エラーには行番号、列番号、エラーコードが付きます。メッセージは日本語（既定）と英語に対応しています。
- 出力の形式は、属性が `@名前`、テキストが `#text`、繰り返しの要素がリストです。

## クイックスタート

```python
import expatjson

doc = expatjson.parse('<book id="1"><title>珈琲</title><tag>a</tag><tag>b</tag></book>')
print(doc)
# {'book': {'@id': '1', 'title': '珈琲', 'tag': ['a', 'b']}}

print(expatjson.to_json('<a><b>1</b></a>'))
# {"a":{"b":"1"}}
```

## 速度

Windows 10、Python 3.11 で、生成した XML を変換した時間です（7 回の中央値）。値は文書の内容や環境によって
変わります。手元では `python bench/bench.py` で測れます。

| パーサー | 1.5 KiB | 149 KiB | 3 MiB |
|---|---:|---:|---:|
| **expatjson (native)** | **0.18 ms** | **11.2 ms** | **264 ms** |
| expatjson (Python) | 0.30 ms | 27.3 ms | 480 ms |
| xmltodict 1.0.4 | 0.57 ms | 53.2 ms | 1064 ms |

## 次に読む

- [インストール](install.md)
- [使い方](usage.md)
- [エラー処理](errors.md)
- [API リファレンス](api.md)
