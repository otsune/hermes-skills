# Google Health API — filter 式の例

公式: [dataPoints.list](https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/list)

## 共通

- 時刻は UTC、ISO-8601、`Z` サフィックス推奨
- `pageSize`（最大 250）、`pageToken` でページング
- URL パスの data type は **kebab-case**（例: `heart-rate`）
- `filter` 内のフィールドは型ごとの REST スキーマに従う（多くは snake_case）

## Interval 型（歩数・距離）

```
steps.interval.start_time >= "2026-06-21T00:00:00Z" AND steps.interval.start_time < "2026-06-28T00:00:00Z"
```

日次集計が目的なら **dailyRollUp**（POST）を優先。`range` は `start` / `end`（`CivilTimeInterval`）。詳細: `references/api-v4-payloads.md`。

## Sample 型（心拍・体重）

v4 の list フィルタは **`{type}.sample_time.physical_time`**（RFC-3339）。`*.sample.start_time` は 400 になる。

心拍（例）:

```
heart_rate.sample_time.physical_time >= "2026-06-21T00:00:00Z" AND heart_rate.sample_time.physical_time < "2026-06-28T00:00:00Z"
```

体重（例）:

```
weight.sample_time.physical_time >= "2026-06-21T00:00:00Z" AND weight.sample_time.physical_time < "2026-06-28T00:00:00Z"
```

日次集計（歩数・距離）の `dailyRollUp` リクエスト body の `range` は **CivilTimeInterval** で、`start` / `end`（各 `date` オブジェクト）。`startTime` / `endTime` は v4 では無効。

フィールド名が 403/400 になる場合は [list の filter 表](https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/list) と `references/api-v4-payloads.md` を照合する。

## Session 型（睡眠）

終了時刻で絞る（参考実装と同じ）:

```
sleep.interval.end_time >= "2026-06-21T00:00:00Z" AND sleep.interval.end_time < "2026-06-28T00:00:00Z"
```

## OAuth 注意

- **include_granted_scopes は付けない**（旧 Google Fit スコープ混在で data 読み取り 403 になる事例あり）
- 要求するのは `googlehealth.*` のみ（`scripts/gh_config.py` の `SCOPES`）