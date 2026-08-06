# Cron: 毎朝の健康ブリーフィング → Telegram

Hermes `cronjob` で `gh_fetch` 結果を要約し、**gateway 経由で Telegram DM** に配信するレシピ。

## 前提

- `google-health-api` スキルがインストール済み、`gh_auth.py` で `token.json` あり
- `hermes gateway` が動作し Telegram が **connected**（`gateway_state.json`）
- 配信先 chat_id: `${HERMES_HOME}/channel_directory.json` の `platforms.telegram[].id`（DM なら `thread_id` は null）

## 推奨 cron 設定

| 項目 | 例 |
|------|-----|
| `schedule` | `0 11 * * *`（毎日 11:00、マシンのローカル TZ） |
| `skills` | `["google-health-api"]` |
| `enabled_toolsets` | `["terminal", "file", "skills"]` |
| `deliver` | `telegram:<chat_id>` または **トピック指定** `telegram:<chat_id>:<thread_id>`（例: `telegram:7663315679:580`） |
| `attach_to_session` | `true`（返信で続きの相談を可能に） |

**TUI から作った cron** は `deliver=origin` だと GUI セッションにしか届かない。Telegram には必ず `deliver=telegram:<id>` を明示する。

### Telegram DM の特定トピック（スレッド）へ届ける

`chat_id` のみだと DM のメインに届き、フォーラムトピックには入らない。3 段形式:

```text
telegram:<chat_id>:<thread_id>
```

| 情報の取り方 | 例 |
|--------------|-----|
| `channel_directory.json` の `platforms.telegram[]` | `id` が `7663315679:580` → `deliver=telegram:7663315679:580` |
| 会話の `thread: 580` | 同じ chat_id と組み合わせる |

```bash
hermes cron edit <job_id> --deliver "telegram:<chat_id>:<thread_id>"
```

健康ブリーフィングと OAuth 日次監視を同じトピックに揃えるなら、**両方の job_id** に同じ `deliver` を設定する。

## プロンプト骨子（コピー用）

自己完結・無人・日本語。ユーザー身長などはメモリー（`user`）があれば参照し、プロンプトにも「身長180cm」等を書いておくと cron 単体でもブレにくい。

1. スキルルートで `python scripts/gh_fetch.py --days 5 --pretty`
2. 歩数・睡眠・体重・心拍の傾向を読み取り、**生 JSON は貼らない**
3. 出力形式:
   - **段落1（2〜3文、120〜220字）**: データに触れた所見と今日の行動ヒント
   - **段落2（箇条書き3〜4）**: おすすめワークアウト候補。次をベースに優先順位・時間・強度を具体化:
     - ウォーキング（時間・歩数目標）
     - 自宅筋トレ（下半身・体幹・上肢から2種）
     - **フィットボクシング**（シャドー／軽コンビ 3〜12分。心拍・睡眠に応じて強度調整）
     - ストレッチ＋呼吸（睡眠が短い日は優先）
   - **締め1文**で励まし
4. ルール:
   - 歩数が少ない日 → ウォーキング＋**軽めフィットボクシング**を前に
   - 睡眠が短い日 → 高強度を避け、フィットボクシングはシャドーのみ等と明記
   - 体重は単日で断定せず短期変動で述べる
   - BMI 等はユーザー身長（メモリー）と `weight_samples` 最新で計算可
5. 失敗時: `python scripts/gh_auth.py --force` を1段落で案内

## OAuth 日次監視（再認証アラート）

| 項目 | 例 |
|------|-----|
| `schedule` | `0 8 * * *`（毎朝 8:00、ブリーフィングより前） |
| `no_agent` | `true` |
| `script` | `google-health-token-check.py`（`~/AppData/Local/hermes/scripts/` に配置。skill の `scripts/gh_token_cron_check.py` と同期） |
| `workdir` | google-health-api スキルルートの絶対パス |
| `deliver` | ブリーフィングと同じ `telegram:<chat_id>` または `telegram:<chat_id>:<thread_id>` |

成功時は stdout 空のため **Telegram には送られない**（ウォッチドッグパターン）。失敗時のみ再認証手順を配信。

## テスト

```bash
hermes cron run <job_id>
# または cronjob action=run job_id=<job_id>
```

| 確認先 | 期待 |
|--------|------|
| `hermes cron list` / `jobs.json` の `last_status` | `ok` |
| `last_delivery_error` | `null` |
| `hermes cron status` | Gateway 稼働 |
| `%LOCALAPPDATA%\\hermes\\cron\\output\\<job_id>\\`（Windows） | 最新 `*.md` の `## Response` |

トピック配信なら `deliver` が **3 段**か確認。短時間の二重 `run` で CLI が `Ran now: failed` と出ても、`jobs.json` の最終 `last_status` と output の最新ファイルで判断する。

## GitHub 正本

スクリプト修正後は `references/publishing-to-hermes-skills.md` に従い `otsune/hermes-skills` へ同期する。