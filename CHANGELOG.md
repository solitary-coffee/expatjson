# 変更履歴

## 0.1.0

- 最初の版。Python 版の解析、任意の高速版（ネイティブ）、日本語（初期設定）と英語のエラー、安全のための上限。
- Python 3.9〜3.14 向けのビルド済み版。
- `backend="native"`（`--backend native`）で高速版を強制。使えない場合は `BackendUnavailableError`。
