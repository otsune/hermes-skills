# Google Health API v4 — リクエスト/レスポンス（読み取り）

公式: [dailyRollUp](https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/dailyRollUp)、[list](https://developers.google.com/health/reference/rest/v4/users.dataTypes.dataPoints/list)

## dailyRollUp（歩数・距離）

**POST** `.../dataTypes/{steps|distance}/dataPoints:dailyRollUp`

```json
{
  "range": {
    "start": { "date": { "year": 2026, "month": 6, "day": 21 } },
    "end": { "date": { "year": 2026, "month": 6, "day": 28 } }
  },
  "windowSizeDays": 1
}
```

| 誤り | 正しい |
|------|--------|
| `range.startTime` / `range.endTime` | `range.start` / `range.end`（`CivilTimeInterval`） |

**レスポンス（抜粋）:** 各要素は `DailyRollupDataPoint`

- `civilStartTime.date` — 集計日
- `steps.countSum` または `distance.millimetersSum` — しばしば **文字列**（`int()` で変換）

`gh_client._rollup_steps_summary` / `_rollup_distance_km` はネスト形を優先してパースする。

## list + filter（心拍・体重）

Sample 型は **AIP-160** の `sample_time.physical_time` パターン:

```
heart_rate.sample_time.physical_time >= "2026-06-21T00:00:00Z" AND heart_rate.sample_time.physical_time < "2026-06-28T00:00:00Z"
weight.sample_time.physical_time >= "2026-06-21T00:00:00Z" AND weight.sample_time.physical_time < "2026-06-28T00:00:00Z"
```

400 `Member 'heart_rate.sample.start_time' is not supported` → 上記フィールドに差し替え。

**心拍 DataPoint（抜粋）:**

```json
{
  "heartRate": {
    "sampleTime": { "physicalTime": "2026-06-27T22:19:00Z" },
    "beatsPerMinute": "63"
  }
}
```

- トップレベルは `heartRate`（camelCase）
- `beatsPerMinute` は数値でも **文字列** でも来る

## list + filter（睡眠）

```
sleep.interval.end_time >= "2026-06-21T00:00:00Z" AND sleep.interval.end_time < "2026-06-28T00:00:00Z"
```

**睡眠 DataPoint（抜粋）:** 区間は **`sleep.interval`**（トップレベル `interval` ではない）

```json
{
  "sleep": {
    "interval": {
      "startTime": "2026-06-26T19:27:00Z",
      "endTime": "2026-06-27T04:02:00Z"
    },
    "type": "STAGES"
  }
}
```

`duration` が無いときは start/end の差分で `duration_minutes` を算出。

## よくある API エラー文言 → 対処

| メッセージ（抜粋） | 原因 | 対処 |
|-------------------|------|------|
| `Unknown name "startTime" at 'range'` | dailyRollUp の `CivilTimeInterval` フィールド名 | `range.start` / `range.end` に変更（`gh_client.daily_rollup`） |
| `Member 'heart_rate.sample.start_time' is not supported` | 旧フィルタフィールド | `heart_rate.sample_time.physical_time`（体重は `weight.sample_time.physical_time`） |
| `INVALID_DATA_POINT_FILTER` + 上記 Member | 同上 | `references/filter-examples.md` と list 公式の filter 表を照合 |

## 切り分け手順（Hermes）

1. `gh_auth.py --check` → トークン OK
2. `gh_fetch.py --type steps --pretty` → dailyRollUp の `range` を疑う
3. 心拍だけ 400 → filter フィールドを `sample_time.physical_time` に
4. 睡眠が null → `sleep.interval` パースを疑う
5. `heart_rate.count` が 0 で `raw_counts.heart_rate` が大きい → BPM の文字列パースを疑う

実装の正: 本 skill の `scripts/gh_client.py`（v1.0.2 以降）。