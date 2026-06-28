# Google Cloud / OAuth セットアップ

公式: [Set up Google Cloud and OAuth](https://developers.google.com/health/setup)

## チェックリスト

- [ ] プロジェクト作成または既存プロジェクト選択
- [ ] [Google Health API を有効化](https://console.developers.google.com/apis/library/health.googleapis.com)
- [ ] OAuth 2.0 クライアント ID 作成（**Web アプリケーション**）
- [ ] **承認済みのリダイレクト URI** に `http://127.0.0.1:8000/callback` を追加（本 skill のデフォルト）
- [ ] [Audience](https://console.developers.google.com/auth/audience) で **Testing** + テストユーザーに自分の Google メールを追加
- [ ] [Data Access / Scopes](https://console.developers.google.com/auth/scopes) で Google Health API の readonly スコープを追加（`references/data-types-priority.md` 参照）
- [ ] クライアント ID / シークレットを保存: JSON → `${HERMES_HOME}/credentials/google-health/`、または `GOOGLE_CLIENT_*` を Hermes 標準 `${HERMES_HOME}/.env` に（`references/credentials-oauth.md`）

## リダイレクト URI

| 用途 | URI |
|------|-----|
| 本 skill（ローカル OAuth） | `http://127.0.0.1:8000/callback` |
| Google クイック設定の例 | `https://www.google.com`（本 skill では未使用） |

Console の OAuth クライアントに **skill が使う URI と完全一致** させる。

## トークンと Testing モード

| 状態 | 挙動 |
|------|------|
| Publishing status: **Testing** | リフレッシュトークンは **最大 7 日**で失効しうる |
| **Production（Published）** | リフレッシュトークンは通常長期 |

再認証:

```bash
python scripts/gh_auth.py --force
```

## 日本語補足（任意）

[Google Health API の設定手順（note）](https://note.com/yuki_tech/n/n7f31deaed7d4)

## 403 が出るとき

1. テストユーザーに自分のメールが入っているか
2. Data Access のスコープが不足していないか
3. 旧 Google Fit スコープ混在 → `googlehealth.*` のみで再認証
4. `token.json` を削除して `gh_auth.py --force`