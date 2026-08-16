# hermes-skills

Hermes Agent 向けのスキル集（Cloudflare 運用・Google Health API・X 短報・日本語ライティングなど）。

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

書きスキルは Codex 向けに GitHub CLI の `gh skill` で導入します（`cognitive-rhythm-writing` は `japanese-tech-writing` を必須の併用スキルとして参照するため、両方を導入）。

```shell
gh skill install otsune/hermes-skills japanese-tech-writing --agent codex --scope user
gh skill install otsune/hermes-skills cognitive-rhythm-writing --agent codex --scope user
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
| `japanese-tech-writing` | 技術書、記事、ドキュメント、解説文の整形、論証、視点、冗長さを点検する（Codex向け） |
| `cognitive-rhythm-writing` | 密度はあるが平坦な説明文に、事実を変えず認知モードの切替と読み進める推進力を作る。`japanese-tech-writing` を必須併用（Codex向け） |

書きスキルの設計仕様は `docs/superpowers/specs/2026-08-16-japanese-writing-skills-design.md`。各スキルの規範は次のGistを原典として整備したもので、現在版には Agent Skills 準拠とその後の改訂が含まれます。

- `japanese-tech-writing`：[日本語テクニカルライティングのルール](https://gist.github.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d)
- `cognitive-rhythm-writing`：[原典Gist](https://gist.github.com/k16shikano/eb2929f13ed19c97188393d297be8432)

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
