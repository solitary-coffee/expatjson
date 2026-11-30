# お問い合わせ

[Issues](https://github.com/solitary-coffee/expatjson/issues) か <kikukazu.kk0226@gmail.com> までご連絡ください。
脆弱性の報告は [SECURITY](https://github.com/solitary-coffee/expatjson/blob/main/SECURITY.md) の方法でお願いします。

## 脆弱性の報告

脆弱性を見つけた場合は、公開の Issue には書かず、GitHub の Security タブにある「Report a vulnerability」から
報告してください。実際のデータは添付せず、再現できる最小の例を送ってください。

expatjson は DTD と実体宣言を受け付けず、入力サイズと要素の階層に上限を設けています。
同梱している Expat のバージョンは `third_party/expat/VERSION` に記載しています。

連絡先: <kikukazu.kk0226@gmail.com>

## ライセンス

[MIT License](https://github.com/solitary-coffee/expatjson/blob/main/LICENSE) © 孤独のコーヒー

[Expat](https://libexpat.github.io/)（MIT License、`third_party/expat/COPYING`）を同梱しています。
C++ 拡張には [pybind11](https://github.com/pybind/pybind11)（BSD-3-Clause）を使用しています。
