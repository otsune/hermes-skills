# hermes-skills

Hermes Agent 向けのスキル集（Cloudflare 運用・Google Health API・X 短報など）。

## インストール

```bash
# 個別スキル
hermes skills install https://github.com/otsune/hermes-skills/workers-ai
hermes skills install https://github.com/otsune/hermes-skills/wrangler
hermes skills install https://github.com/otsune/hermes-skills/cloudflare-tunnel
hermes skills install https://github.com/otsune/hermes-skills/google-health-api
hermes skills install https://github.com/otsune/hermes-skills/whathappened
hermes skills install https://github.com/otsune/hermes-skills/github
```

## 収録スキル

| スキル | 説明 |
|--------|------|
| `workers-ai` | Cloudflare Workers AI 推論スキル |
| `wrangler` | Wrangler CLI 操作・デプロイ・管理スキル |
| `cloudflare-tunnel` | Cloudflare Tunnel（cloudflared）運用スキル |
| `google-health-api` | Google Health API **v4** から歩数・距離・睡眠・心拍・体重を取得（`gh_auth` / `gh_fetch`、`verify_gh_config`、OAuth・フィルタ早見） |
| `whathappened` | X上の出来事+世論の短報（Hermes `x_search`） |
| `github` | GitHub 運用統合スキル（auth・repo・issues・PR・code-review・計測）。コミット/PR 文面は tbaggery + cbea.ms 7ルール + Conventional Commits + Google style をゲートに適用 |

### `google-health-api` クイックスタート

```bash
# skill ルートに cd（例: ~/.hermes/skills/productivity/google-health-api または install 先）
python scripts/verify_gh_config.py
python scripts/gh_auth.py          # 初回のみ
python scripts/gh_fetch.py --pretty
```

v4 の `dailyRollUp`・list フィルタの注意は `google-health-api/references/api-v4-payloads.md` を参照。

## ライセンス

MIT
