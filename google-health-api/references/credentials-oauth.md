# OAuth 資格情報（Hermes 標準 .env と Console JSON）

`scripts/gh_config.py` の `load_credentials()` / `require_env()` が読み込む。

## パス（Hermes 標準）

| 用途 | パス |
|------|------|
| **Hermes ホーム** | `$HERMES_HOME`（未設定時: Windows で `%LOCALAPPDATA%\hermes` が存在すればそれ、なければ `~/.hermes`） |
| **API シークレット用 .env** | **`${HERMES_HOME}/.env`** — `hermes config env-path` と同じ |
| **OAuth JSON / token** | `${HERMES_HOME}/credentials/google-health/`（`client_secret_*.json`、`token.json`） |

Windows の Hermes デスクトップでは `HERMES_HOME` = `%USERPROFILE%\AppData\Local\hermes` が一般的。`~/.hermes` だけを見て「未設定」と誤判定しない。

## 読み込み順（`load_dotenv_file` は既存 env を上書きしない）

1. **`${HERMES_HOME}/.env`** — `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` 等（推奨）
2. **`credentials/google-health/.env`** — Hermes `.env` に**無いキーだけ**補完（後方互換。Hermes 側に既にあるキーは skill 配下では上書きできない）
3. **`client_secret_*.json`**（または `GOOGLE_OAUTH_CLIENT_JSON`）— ID/Secret/redirect がまだ無いとき

## JSON の置き場所（自動検出）

`${HERMES_HOME}/credentials/google-health/` 内:

- `credentials.json` / `client_secret.json` / `oauth_client.json`
- `client_secret_*.json`（複数ある場合は更新日時が最新の1件）

Console からダウンロードした JSON をそのままコピー可。`templates/client_secret.example.json` 参照。

## JSON から自動設定される値

| フィールド | 環境変数 |
|------------|----------|
| `web.client_id` / `installed.client_id` | `GOOGLE_CLIENT_ID` |
| `client_secret` | `GOOGLE_CLIENT_SECRET` |
| `redirect_uris[0]` | `GOOGLE_REDIRECT_URI` |
| （ポート） | URI から算出。`.env` の `OAUTH_PORT` があればそちら優先 |

## リダイレクト URI の落とし穴

| Console / JSON の例 | ローカル待ち受けポート |
|---------------------|------------------------|
| `http://127.0.0.1:8000/callback` | **8000**（skill 推奨） |
| `http://127.0.0.1/callback`（ポート省略） | **80** |

Console・JSON・`GOOGLE_REDIRECT_URI`・実際の待ち受けを完全一致。`localhost` と `127.0.0.1` の混在も `redirect_uri_mismatch` の原因。

## Health API が動くか確認する順序

1. `python scripts/gh_auth.py --check` → OK なら `token.json` 有効
2. 未認証なら `python scripts/gh_auth.py`（ブラウザ OAuth）
3. `python scripts/gh_fetch.py --pretty`

**JSON 読み込み OK ≠ API 動作 OK** — `token.json` が無ければ `gh_fetch` は未認証。

## OAuth Testing モード・トークン運用

| 事象 | 対応 |
|------|------|
| アクセストークン期限切れ | `gh_auth.py` / `gh_fetch` が自動 refresh（約1時間ごと） |
| `invalid_grant` / refresh_token 7日失効（Testing） | **リフレッシュでは復旧不可** → `python scripts/gh_auth.py --force` |
| 無人 cron | 日次 `python scripts/gh_token_cron_check.py`（`no_agent` cron + `deliver=telegram:<id>`）。成功時は無出力で配信なし、失敗時のみ Telegram に再認証案内 |
| 本番公開 + CASA | restricted スコープ向け。個人利用では 7 日ごとの再同意リマインド運用が現実的 |

認可 URL は `access_type=offline` と `prompt=consent` で refresh_token 欠落を防ぐ（`gh_auth.py`）。

## クイック検証（エージェント向け）

skill ルートで `python scripts/verify_gh_config.py`（アドホック・CI ではない）。

アドホック検証で一時 `HERMES_HOME` を設定したあと本番パスを試す場合は、検証前に `os.environ.pop("HERMES_HOME", None)` してから `gh_config` を再 import する。残った `HERMES_HOME` で実ユーザーの JSON が見えなくなる。

## GCP 手順

`references/setup-gcp.md` のチェックリスト順で案内する。