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

## Writer プロファイル再現（日本語執筆スキル郡）

`writer` プロファイルの SOUL が必須スキルとして要求する4種の日本語執筆スキル。Hermes Agent では個別に導入します。詳細手順は [`docs/writer-profile-setup.md`](docs/writer-profile-setup.md)。

```bash
# 収録スキル（このリポジトリ）
hermes skills install https://github.com/otsune/hermes-skills/japanese-tech-writing
hermes skills install https://github.com/otsune/hermes-skills/cognitive-rhythm-writing

# 外部スキル（各作者リポジトリ）
hermes skills install https://github.com/coji/natural-japanese          # skills/natural-japanese/
hermes skills install https://github.com/iKora128/stop-ai-slop-jp
```

執筆パイプラインの適用順序（`writer` プロファイルの SOUL 準拠）:

1. **構造・規範** — `japanese-tech-writing`（整形・段落構成・論証・空句排除）
2. **認知リズム** — `cognitive-rhythm-writing`（観察→逡巡→断定→再観察の緩急）※ 1と併用前提
3. **文書タイプ照合・機械検査** — `natural-japanese`（`lint.py`・`outline.py`・`terms.py`）
4. **AI臭除去** — `stop-ai-slop-jp`（主体・主張・構造まで含めて修正）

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

収録スキルの GitHub URL:

- `japanese-tech-writing`: https://github.com/otsune/hermes-skills/tree/main/japanese-tech-writing
- `cognitive-rhythm-writing`: https://github.com/otsune/hermes-skills/tree/main/cognitive-rhythm-writing
- `workers-ai`: https://github.com/otsune/hermes-skills/tree/main/workers-ai
- `wrangler`: https://github.com/otsune/hermes-skills/tree/main/wrangler
- `cloudflare-tunnel`: https://github.com/otsune/hermes-skills/tree/main/cloudflare-tunnel
- `google-health-api`: https://github.com/otsune/hermes-skills/tree/main/google-health-api
- `whathappened`: https://github.com/otsune/hermes-skills/tree/main/whathappened
- `github`: https://github.com/otsune/hermes-skills/tree/main/github

外部スキル（writer プロファイルで併用、このリポジトリには含まない）:

- `natural-japanese`: https://github.com/coji/natural-japanese （`skills/natural-japanese/` を導入）
- `stop-ai-slop-jp`: https://github.com/iKora128/stop-ai-slop-jp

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
