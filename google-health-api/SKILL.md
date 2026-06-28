---
name: google-health-api
description: "Use when fetching steps, distance, sleep, heart rate, or weight from Google Health API v4. OAuth setup, gh_auth/gh_fetch scripts, scope and filter reference."
version: 1.0.0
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

- 資格情報: `~/.hermes/credentials/google-health/.env`
- トークン: `~/.hermes/credentials/google-health/token.json`
- 公式: [Setup](https://developers.google.com/health/setup)、[Data types](https://developers.google.com/health/data-types)

## When to Use

- ユーザーが Google Health / Fitbit 移行後の健康データを Hermes から読みたいとき
- 直近 N 日の歩数・睡眠などを JSON で取得し、要約や cron に渡すとき
- GCP OAuth・スコープ・403 トラブルを切り分けるとき

**Don't use for:** データの書き込み、ECG/IRN の初版サポート、Gemini 連携（参考リポの playground は対象外）。

## 前提

1. GCP で Health API 有効化と OAuth クライアント（手順: `references/setup-gcp.md`）
2. Python 依存: `httpx`（`python -m pip install httpx`）
3. リダイレクト URI: `http://127.0.0.1:8000/callback`（Console と一致させる）

データ型とスコープ: `references/data-types-priority.md`  
フィルタ例: `references/filter-examples.md`

## 初回セットアップ

```bash
# 1) 資格情報ファイル
mkdir -p ~/.hermes/credentials/google-health
cp templates/env.example ~/.hermes/credentials/google-health/.env
# .env を編集（CLIENT_ID / SECRET）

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

Hermes からは `terminal` で上記を実行し、JSON をパースしてユーザーに要約する。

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

### 週次レポート（cron）

- `cronjob` で prompt に「`google-health-api` skill に従い `gh_fetch.py --days 7` を実行し要約」と **自己完結** で書く
- OAuth は無人で切れるため、失敗時はユーザーに `gh_auth.py --force` を案内

### execute_code

複数型をループするより **`gh_fetch.py` 一発** を優先（トークン更新は `gh_auth` に集約）。

## Common Pitfalls

1. **`.env` の場所** — skill 直下ではなく `~/.hermes/credentials/google-health/.env`
2. **Testing モード** — リフレッシュトークンが約7日で失効 → `--force` 再認証
3. **403 on data reads** — テストユーザー未登録、スコープ不足、旧 Fit スコープ混在（`include_granted_scopes` は使わない）
4. **リダイレクト URI 不一致** — Console と `GOOGLE_REDIRECT_URI` を完全一致
5. **心拍フィルタ 400** — フィールド名が環境で異なる場合は `references/filter-examples.md` と REST リファレンスで修正
6. **シークレットを memory / git に保存しない**

## Verification Checklist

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