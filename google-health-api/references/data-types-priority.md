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

### ⚠️ 取得不可の型（公式 39 型を全件照合・2026-07 確認）

**血圧（収縮期/拡張期 mmHg）は Google Health API に存在しない。** 公式 [Data types](https://developers.google.com/health/data-types) の全 39 型を照合済み。バイタル系で「似たもの」を求められることが多いが、血圧はなく、代わりに下記が取れる。

| ユーザーが求めがちなもの | 本 API での状況 | 代わりに取れる近接型（filter） |
|--------------------------|----------------|-------------------------------|
| 血圧（収縮期/拡張期） | **なし** | —（代替不可） |
| 心拍数 | あり | `heart-rate` |
| 安静時心拍 | あり（Daily） | `daily-resting-heart-rate` |
| 心拍変動(HRV) | あり | `heart-rate-variability` / `daily-heart-rate-variability` |
| 酸素飽和度(SpO2) | あり | `oxygen-saturation` / `daily-oxygen-saturation` |
| 呼吸数 | あり（Daily） | `daily-respiratory-rate` |
| 体温 | あり | `core-body-temperature` |
| 血糖 | あり | `blood-glucose` |

**対応方針:** ユーザーが血圧を求めたら「Google Health API は血圧型を提供していない（公式 39 型に含まれず）」と即答し、再調査は不要。代替手段はメーカー独自 API（Omron 等）、Apple HealthKit、または手動記録。本スキルは歩数・距離・睡眠・心拍・体重の5型で十分と確認済み（2026-07）。