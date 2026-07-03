---
name: google-health-api
description: "Use when fetching steps, distance, sleep, heart rate, or weight from Google Health API v4. OAuth setup, gh_auth/gh_fetch scripts, scope and filter reference."
version: 1.0.4
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [google-health, oauth, fitness, health-api, fitbit-migration]
    related_skills: [google-workspace]
---

# Google Health API データ取得

## Overview

Google Health API（`https://health.googleapis.com/v4`）から **歩数・距離・睡眠・心拍・体重** を取得する手順とスクリプト。参考実装: [yuki-dev26/google-health-api](https://github.com/yuki-dev26/google-health-api) の OAuth / dailyRollUp / sleep list パターンを Hermes 向けに縮小。

- 資格情報: **Hermes 標準** `${HERMES_HOME}/.env`（`hermes config env-path`）の `GOOGLE_CLIENT_*`、または `${HERMES_HOME}/credentials/google-health/client_secret_*.json`（詳細: `references/credentials-oauth.md`）
- トークン: `${HERMES_HOME}/credentials/google-health/token.json`
- 公式: [Setup](https://developers.google.com/health/setup)、[Data types](https://developers.google.com/health/data-types)

## When to Use

- ユーザーが Google Health / Fitbit 移行後の健康データを Hermes から読みたいとき
- 直近 N 日の歩数・睡眠などを JSON で取得し、要約や cron に渡すとき
- ユーザーが健康データに基づく運動アドバイスや、毎朝 Telegram への定期ブリーフィングを設定したいとき（`references/cron-telegram-health-briefing.md`）
- GCP OAuth・スコープ・403 トラブルを切り分けるとき

**Don't use for:** データの書き込み、ECG/IRN の初版サポート、Gemini 連携（参考リポの playground は対象外）。

## インストール（skill 本体）

| 経路 | コマンド |
|------|----------|
| **GitHub（推奨・共有）** | `hermes skills install https://github.com/otsune/hermes-skills/google-health-api` |
| ローカル開発コピー | `~/AppData/Local/hermes/skills/productivity/google-health-api`（Windows）または `~/.hermes/skills/productivity/google-health-api` |

インストール後は `skill_view(name='google-health-api')` で `scripts/` のパスを確認し、`terminal` の cwd を **skill ルート** にしてから `python scripts/gh_*.py` を実行する。

メンテナ向け: ローカル変更を `otsune/hermes-skills` に反映する手順は `references/publishing-to-hermes-skills.md`。

## 前提

1. GCP で Health API 有効化と OAuth クライアント（手順: `references/setup-gcp.md`）
2. Python 依存: `httpx`（`python -m pip install httpx`）
3. リダイレクト URI: `http://127.0.0.1:8000/callback`（Console と一致させる）

データ型とスコープ: `references/data-types-priority.md`  
フィルタ例: `references/filter-examples.md`  
v4 のリクエスト/レスポンス形（400 切り分け）: `references/api-v4-payloads.md`  
Telegram 定期配信（cron）: `references/cron-telegram-health-briefing.md`

## 初回セットアップ

```bash
# 1) 資格情報 — references/credentials-oauth.md
#    hermes config env-path で Hermes 標準 .env のパスを確認
mkdir -p "${HERMES_HOME:-$HOME/.hermes}/credentials/google-health"

# A) Console の client_secret_*.json を credentials 配下へ（推奨）
cp /path/to/client_secret_*.json "${HERMES_HOME:-$HOME/.hermes}/credentials/google-health/"

# B) または Hermes 標準 .env に GOOGLE_CLIENT_ID / SECRET を追記（templates/env.example）

# 2) skill ディレクトリへ移動（パスは環境に合わせる）
cd ~/AppData/Local/hermes/skills/productivity/google-health-api

# 3) OAuth（ブラウザが開く）
python scripts/gh_auth.py

# 4) 直近7日をまとめて取得
python scripts/gh_fetch.py --pretty
```

**完了条件:** `gh_fetch.py` が JSON を stdout に出し、`steps_daily` / `sleep_sessions` 等のキーが含まれる（データが無い日は空配列でも可）。

## 日常の取得コマンド

| 目的 | コマンド |
|------|----------|
| まとめて取得（既定7日） | `python scripts/gh_fetch.py --pretty` |
| 期間変更 | `python scripts/gh_fetch.py --days 14 --pretty` |
| 歩数のみ（生 rollup） | `python scripts/gh_fetch.py --type steps --pretty` |
| 睡眠のみ | `python scripts/gh_fetch.py --type sleep --pretty` |
| 心拍のみ | `python scripts/gh_fetch.py --type heart_rate --pretty` |
| 体重のみ | `python scripts/gh_fetch.py --type weight --pretty` |
| 未認証なら認証してから | `python scripts/gh_fetch.py --auth --pretty` |
| トークン確認 | `python scripts/gh_auth.py --check` |
| 再認証（Testing 7日失効時） | `python scripts/gh_auth.py --force` |

Hermes からは `terminal` で上記を実行し、JSON をパースしてユーザーに要約する。ユーザーが日本語会話を希望している場合は、表形式の要約を日本語で返す（生 JSON の丸投げは避ける）。

## 取得 JSON の形（まとめ取得）

| キー | 内容 |
|------|------|
| `steps_daily` | `[{date, steps}, ...]` |
| `distance_daily_km` | `[{date, distance_km}, ...]` |
| `sleep_sessions` | `[{start, end, duration_minutes}, ...]` |
| `heart_rate` | `{count, avg_bpm, min_bpm, max_bpm}` |
| `weight_samples` | `[{time, kg}, ...]` |
| `profile` | `{healthUserId, age}` |

## Hermes レシピ

### 「昨日の歩数は？」

1. `gh_fetch.py --days 2 --pretty`
2. `steps_daily` の最終日を回答

### 健康・運動アドバイス（対話）

1. `gh_fetch.py --days 14 --pretty`（またはユーザー指定日数）
2. 日本語で表形式または短文で要約。身長は `memory`（user）があれば BMI 目安に利用（急激な減量は勧めない）
3. ワークアウト候補は **ウォーキング / 自宅筋トレ / フィットボクシング / ストレッチ** からデータに合わせて優先付け。睡眠が短い日は高強度・長時間のフィットボクシングを避けシャドー中心と明記

### 毎朝 Telegram ブリーフィング（cron）

手順・プロンプト骨子・`deliver=telegram:<chat_id>` は **`references/cron-telegram-health-briefing.md`** を参照。週次要約だけなら下記の簡易 cron でも可。

### 週次レポート（cron・簡易）

- `cronjob` で prompt に「`google-health-api` skill に従い `gh_fetch.py --days 7` を実行し要約」と **自己完結** で書く
- OAuth は無人で切れるため、失敗時はユーザーに `gh_auth.py --force` を案内

### execute_code

複数型をループするより **`gh_fetch.py` 一発** を優先（トークン更新は `gh_auth` に集約）。

### エージェント向け: `gh_fetch` が 400 のとき

1. **同じコマンドをエラーメッセージを変えずに繰り返さない** — API ペイロードかパースの不整合が原因のことが多い。
2. `gh_fetch.py --type steps --pretty` で dailyRollUp だけ切り分け（歩数 OK なら `range` は通っている）。
3. 心拍・体重の 400 → `references/api-v4-payloads.md` の filter 表と `scripts/gh_client.py` の `list_heart_rate` / `list_weight` を照合して修正。
4. 修正後はまとめ取得 `gh_fetch.py --pretty` を再実行。心拍はページ数が多く **数十秒〜数分** かかることがある（`timeout` を十分に）。
5. ローカルで直したら GitHub 正本へ同期 — `references/publishing-to-hermes-skills.md`（`__pycache__` はコミットしない）。

## Common Pitfalls

1. **資格情報の場所** — `GOOGLE_CLIENT_*` は **Hermes 標準** `${HERMES_HOME}/.env`（`hermes config env-path`）。JSON と `token.json` は `credentials/google-health/`（`references/credentials-oauth.md`）
2. **JSON の redirect 省略** — `http://127.0.0.1/callback` はポート **80** 待ち受け。推奨は Console で `:8000` に揃える（`references/credentials-oauth.md`）
3. **Testing モードと無人自動化の限界** — GCP OAuth 同意画面が **Testing** のとき **refresh_token 自体**が約7日で失効し、アクセストークンのリフレッシュでは延命できない。失効後は `python scripts/gh_auth.py --force`（ブラウザ再同意）が必須。Health スコープは **restricted** 区分のため本番公開には **CASA** セキュリティ評価が前提となり、個人・小規模利用では **完全無人の恒久自動化は原理的に困難**。現実解: 日次 `gh_auth.py --check`（cron）で早期検知し、NG 時はユーザーへ再認証を案内（agmsg / Telegram 等）。初回・再認証 URL には `prompt=consent` を付与し refresh_token 欠落を防ぐ（`gh_auth.py` 実装済み）
4. **403 on data reads** — テストユーザー未登録、スコープ不足、旧 Fit スコープ混在（`include_granted_scopes` は使わない）
5. **リダイレクト URI 不一致** — Console・JSON・`GOOGLE_REDIRECT_URI` を完全一致（`127.0.0.1` vs `localhost` も不可）
6. **心拍・体重フィルタ 400** — v4 では `*.sample.start_time` は無効。`heart_rate.sample_time.physical_time` / `weight.sample_time.physical_time` を使う（`references/filter-examples.md`）
7. **dailyRollUp 400（Unknown startTime/endTime）** — `range` は `CivilTimeInterval`: フィールド名は **`start` / `end`**（`startTime`/`endTime` ではない）。`scripts/gh_client.py` の `daily_rollup` を参照（`references/api-v4-payloads.md`）
8. **心拍 count=0 だが raw_counts は多い** — レスポンスの `heartRate.beatsPerMinute` が文字列のことがある。数値と文字列の両方をパースする
9. **睡眠が null** — `DataPoint` はトップレベル `interval` ではなく **`sleep.interval`** に入る。要約は interval の start/end から duration を計算
10. **シークレットを memory / git に保存しない** — リポには `templates/*.example` のみ。`client_secret_*.json` / `token.json` は skill ルートの `.gitignore` 参照
11. **skill パス** — `hermes skills install` 後は cwd を skill ルートにしないと `python scripts/...` が失敗する（`skill_view` で `skill_dir` を確認）
12. **JSON 読み込み ≠ API 動作** — `client_secret_*.json` が読めても `token.json` が無ければ `gh_fetch` は未認証。先に `gh_auth.py`
13. **gh_fetch 一括取得が途中で失敗** — `fetch_health_bundle` は心拍を全ページ取得するため遅い。切り分けは `--type steps` など単体型で試し、400 なら `references/api-v4-payloads.md` の形を `gh_client.py` と照合
14. **cron が Telegram に届かない** — TUI から `deliver=origin` のままだと DM に来ない。`channel_directory.json` の chat_id で `deliver=telegram:<id>` に更新（`references/cron-telegram-health-briefing.md`）

## Verification Checklist

- [ ] `python scripts/verify_gh_config.py` が require_env OK（任意・クイック）
- [ ] 資格情報: `.env` または `client_secret_*.json`（`references/credentials-oauth.md`）
- [ ] `references/setup-gcp.md` のチェックリスト完了
- [ ] `gh_auth.py` で `token.json` 作成
- [ ] `gh_auth.py --check` が OK
- [ ] `gh_fetch.py --pretty` が HTTP 200
- [ ] 要求5種（歩数・距離・睡眠・心拍・体重）のうち、ユーザーデータがある項目が JSON に反映される

## 参考リンク

| 用途 | URL |
|------|-----|
| Setup | https://developers.google.com/health/setup |
| Data types | https://developers.google.com/health/data-types |
| REST | https://developers.google.com/health/reference/rest |
| 参考リポ | https://github.com/yuki-dev26/google-health-api |
| 公開レジストリ | https://github.com/otsune/hermes-skills/tree/main/google-health-api |