# Google Health API — 優先データ型（本 skill）

公式一覧: [Data types](https://developers.google.com/health/data-types)

| ユーザー向け名称 | `filter` | URL path (`dataTypes/...`) | Record | 本 skill の取得方法 |
|------------------|----------|----------------------------|--------|---------------------|
| 歩数 | `steps` | `steps` | Interval | `dailyRollUp`（日別） |
| 距離 | `distance` | `distance` | Interval | `dailyRollUp`（日別・km 換算） |
| 睡眠 | `sleep` | `sleep` | Session | `list` + end_time フィルタ |
| 心拍数 | `heart_rate` | `heart-rate` | Sample | `list` + 期間フィルタ |
| 体重 | `weight` | `weight` | Sample | `list` + 期間フィルタ |

## 必要な OAuth スコープ

| スコープ suffix | データ |
|-----------------|--------|
| `activity_and_fitness.readonly` | 歩数・距離・心拍 |
| `sleep.readonly` | 睡眠 |
| `health_metrics_and_measurements.readonly` | 体重 |
| `profile.readonly` | 年齢等（任意） |

フル URL 例:

```
https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly
https://www.googleapis.com/auth/googlehealth.sleep.readonly
https://www.googleapis.com/auth/googlehealth.health_metrics_and_measurements.readonly
https://www.googleapis.com/auth/googlehealth.profile.readonly
```

GCP **Data Access** で上記を追加すること。

## その他 39 型

栄養・ECG・血糖などは同じ `list` / `dailyRollUp` パターン。拡張するときは `scripts/gh_fetch.py --type <filter>` にエンドポイントマッピングを追加する。