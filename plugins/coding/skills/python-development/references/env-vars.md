# 環境変数と機密情報の管理（.env と mise.toml の使い分け）

秘密と非秘密の使い分けの規則は、`SKILL.md` に従います。Python から `.env` を読むときは、`python-dotenv`（`uv add python-dotenv`）を使います。設定項目が多く、型検証や既定値が必要なときは、`pydantic-settings`（`uv add pydantic-settings`）を使います。`load_dotenv()` は、既存の環境変数を上書きしません。

## `mise.toml` での設定例

```toml
[env]
LOG_LEVEL = "INFO"
APP_PORT = "8000"
# ローカル開発時に .env の内容を mise 経由でも自動読み込みする場合
_.file = ".env"
```
