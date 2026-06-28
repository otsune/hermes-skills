# hermes-skills

Hermes Agent 向けの Cloudflare 関連スキル集。

## インストール

```bash
# 個別スキル
hermes skills install https://github.com/otsune/hermes-skills/workers-ai
hermes skills install https://github.com/otsune/hermes-skills/wrangler
hermes skills install https://github.com/otsune/hermes-skills/cloudflare-tunnel
hermes skills install https://github.com/otsune/hermes-skills/google-health-api
```

## 収録スキル

| スキル              | 説明                                      |
|---------------------|-------------------------------------------|
| `workers-ai`        | Cloudflare Workers AI 推論スキル          |
| `wrangler`          | Wrangler CLI 操作・デプロイ・管理スキル   |
| `cloudflare-tunnel` | Cloudflare Tunnel（cloudflared）運用スキル |
| `google-health-api` | Google Health API v4 から歩数・距離・睡眠・心拍・体重を取得 |

## ライセンス

MIT
```