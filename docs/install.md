# インストール

```bash
pip install expatjson
```

Python 3.9 以降が必要です。次の環境には、C++ 拡張を含むビルド済みの wheel があります。

| OS | CPU | Python |
|---|---|---|
| Windows | x86-64、ARM64（3.11 以降） | 3.9〜3.14 |
| Linux（glibc・musl） | x86-64、ARM64 | 3.9〜3.14 |
| macOS | Intel、Apple シリコン | 3.9〜3.14 |

どちらのパーサーが使われるかは、次のコマンドで確認できます。

```bash
python -c "import expatjson; print(expatjson.backend())"   # native または python
```

??? note "`python` と表示される場合（C++ 拡張をビルドする）"

    上の表にない環境では Python 実装が使われます。C++ 拡張を使うには、コンパイラを用意してから再インストールします。

    | OS | コンパイラ |
    |---|---|
    | Windows | [Build Tools for Visual Studio](https://visualstudio.microsoft.com/ja/visual-cpp-build-tools/) の「C++ によるデスクトップ開発」 |
    | Debian / Ubuntu | `sudo apt install build-essential python3-dev` |
    | Fedora / RHEL | `sudo dnf install gcc-c++ python3-devel` |
    | macOS | `xcode-select --install` |

    ```bash
    EXPATJSON_REQUIRE_NATIVE=1 pip install --no-cache-dir --force-reinstall --no-binary expatjson expatjson
    ```

    PowerShell の場合は、先に `$env:EXPATJSON_REQUIRE_NATIVE="1"` を実行してください。この環境変数を指定すると、
    ビルドに失敗したときに Python 実装で代用せず、エラーで終了します。

??? note "PyPI を使わないインストール"

    ```bash
    # GitHub の最新版（コンパイラがない場合は Python 実装のみ）
    pip install git+https://github.com/solitary-coffee/expatjson.git

    # ダウンロードした wheel
    pip install ./expatjson-<版>-<環境>.whl
    ```
