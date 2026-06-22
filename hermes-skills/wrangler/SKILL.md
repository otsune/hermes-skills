---
name: wrangler
description: Use when deploying, managing, or configuring Cloudflare Workers, Pages, KV, D1, R2, Vectorize, Queues, Workflows, or any Wrangler CLI operations.
---

# Wrangler CLI

Wrangler は Cloudflare Workers および関連サービスを管理するための公式 CLI ツールです。

## 主なコマンド

| コマンド                  | 用途                              |
|---------------------------|-----------------------------------|
| `wrangler deploy`         | Worker / Pages のデプロイ         |
| `wrangler dev`            | ローカル開発サーバー起動          |
| `wrangler tail`           | リアルタイムログ閲覧              |
| `wrangler kv`             | KV ストア操作                     |
| `wrangler d1`             | D1 データベース操作               |
| `wrangler r2`             | R2 バケット操作                   |
| `wrangler vectorize`      | Vectorize インデックス操作        |
| `wrangler queues`         | Queues 操作                       |
| `wrangler workflows`      | Workflows 操作                    |
| `wrangler pages`          | Pages プロジェクト操作            |
| `wrangler ai`             | Workers AI 関連操作               |

## よく使うパターン

### 新規 Worker 作成

```bash
wrangler generate my-worker
cd my-worker
wrangler deploy
```

### 環境変数 / シークレット

```bash
wrangler secret put API_KEY
wrangler secret list
```

### D1 マイグレーション

```bash
wrangler d1 migrations create my-db "initial schema"
wrangler d1 migrations apply my-db --remote
```

## Hermes での活用

- デプロイ自動化
- シークレット管理
- D1 / R2 / Vectorize のセットアップ
- Workers AI の binding 確認

## 注意点
- `wrangler` は常に最新版を使用（`npm install -g wrangler` または `bunx wrangler`）
- 本番デプロイ前は `wrangler deploy --dry-run` で確認を推奨
```