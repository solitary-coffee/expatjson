# 変換の規則

| XML | 結果 |
|---|---|
| `<a/>` | `{"a": None}` |
| `<a>text</a>` | `{"a": "text"}` |
| `<a x="1"/>` | `{"a": {"@x": "1"}}` |
| `<a x="1">text</a>` | `{"a": {"@x": "1", "#text": "text"}}` |
| `<a><b>1</b></a>` | `{"a": {"b": "1"}}` |
| `<a><b>1</b><b>2</b></a>` | `{"a": {"b": ["1", "2"]}}` |

- 値はすべて文字列です。数値や真偽値には変換しません。
- テキストの前後の空白は削除します。コメントと処理命令は無視します。
- 名前空間の接頭辞は、そのままキーに含まれます。
- テキストと子要素の順序は保持されません。

## 値になる場合とリストになる場合

同じ親の中で、ある名前の要素が **1 つなら値、2 つ以上ならリスト**になります。同じ形式の XML でも、件数によって
結果の型が変わるので注意してください。

```python
one = expatjson.parse("<list><item>A</item></list>")
print(one)
# {'list': {'item': 'A'}}                       1 つの場合は文字列

two = expatjson.parse("<list><item>A</item><item>B</item></list>")
print(two)
# {'list': {'item': ['A', 'B']}}                2 つ以上はリスト

none = expatjson.parse("<list/>")
print(none)
# {'list': None}                                0 件の場合は item のキーがない
```

属性や子要素を持つ場合も同じです。

```python
print(expatjson.parse('<list><item id="1">A</item></list>'))
# {'list': {'item': {'@id': '1', '#text': 'A'}}}

print(expatjson.parse('<list><item id="1">A</item><item id="2">B</item></list>'))
# {'list': {'item': [{'@id': '1', '#text': 'A'}, {'@id': '2', '#text': 'B'}]}}
```

間に別の要素があっても、同じ名前の要素は出現順に 1 つのリストにまとまります。

```python
print(expatjson.parse("<r><a>1</a><b>x</b><a>2</a></r>"))
# {'r': {'a': ['1', '2'], 'b': 'x'}}
```

### 件数によらず同じコードで扱う

`as_list` を通すと、0 件でも 1 件でも常にリストになります。`get_path` は途中のキーがなくても `KeyError` を
送出しません。

```python
for xml in ("<list/>", "<list><item>A</item></list>", "<list><item>A</item><item>B</item></list>"):
    doc = expatjson.parse(xml)
    items = expatjson.as_list(expatjson.get_path(doc, "list", "item"))
    print(items)
# []
# ['A']
# ['A', 'B']
```
