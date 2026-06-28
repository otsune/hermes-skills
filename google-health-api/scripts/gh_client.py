"""Google Health API v4 client — steps, distance, sleep, heart_rate, weight."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import httpx

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from gh_config import (
    DATA_TYPE_PATH,
    HEALTH_API_BASE,
    ROLLUP_TYPES,
    civil_date,
    iso_utc_start,
)


class HealthClient:
    def __init__(self, access_token: str) -> None:
        self._headers = {"Authorization": f"Bearer {access_token}"}

    def _client(self) -> httpx.Client:
        return httpx.Client(timeout=120.0, headers=self._headers)

    def get_profile_summary(self) -> dict[str, Any]:
        with self._client() as client:
            profile = client.get(f"{HEALTH_API_BASE}/users/me/profile").json()
            identity = client.get(f"{HEALTH_API_BASE}/users/me/identity").json()
        age = None
        for key in ("age", "userAge"):
            if isinstance(profile.get(key), (int, float)):
                age = int(profile[key])
                break
        return {
            "healthUserId": identity.get("healthUserId") or identity.get("health_user_id"),
            "age": age,
        }

    def daily_rollup(self, data_type: str, start: date, end: date) -> list[dict]:
        if data_type not in ROLLUP_TYPES:
            raise ValueError(f"dailyRollUp 非対応: {data_type}")
        path = DATA_TYPE_PATH[data_type]
        body = {
            "range": {
                "start": civil_date(start),
                "end": civil_date(end),
            },
            "windowSizeDays": 1,
        }
        url = f"{HEALTH_API_BASE}/users/me/dataTypes/{path}/dataPoints:dailyRollUp"
        with self._client() as client:
            response = client.post(url, json=body)
            response.raise_for_status()
            payload = response.json()
        return payload.get("rollupDataPoints") or payload.get("rollup_data_points") or []

    def list_data_points(
        self,
        data_type: str,
        filter_expr: str,
        page_size: int = 100,
    ) -> list[dict]:
        path = DATA_TYPE_PATH.get(data_type)
        if not path:
            raise ValueError(f"未知の data type: {data_type}")
        url = f"{HEALTH_API_BASE}/users/me/dataTypes/{path}/dataPoints"
        points: list[dict] = []
        page_token: str | None = None
        with self._client() as client:
            while True:
                params: dict[str, str | int] = {
                    "filter": filter_expr,
                    "pageSize": page_size,
                }
                if page_token:
                    params["pageToken"] = page_token
                response = client.get(url, params=params)
                response.raise_for_status()
                payload = response.json()
                batch = payload.get("dataPoints") or payload.get("data_points") or []
                points.extend(batch)
                page_token = payload.get("nextPageToken") or payload.get("next_page_token")
                if not page_token:
                    break
        return points

    def list_sleep(self, start: date, end: date) -> list[dict]:
        filter_expr = (
            f'sleep.interval.end_time >= "{iso_utc_start(start)}" AND '
            f'sleep.interval.end_time < "{iso_utc_start(end)}"'
        )
        raw = self.list_data_points("sleep", filter_expr, page_size=25)
        return _dedupe_sleep(raw)

    def list_heart_rate(self, start: date, end: date) -> list[dict]:
        filter_expr = (
            f'heart_rate.sample_time.physical_time >= "{iso_utc_start(start)}" AND '
            f'heart_rate.sample_time.physical_time < "{iso_utc_start(end)}"'
        )
        return self.list_data_points("heart_rate", filter_expr)

    def list_weight(self, start: date, end: date) -> list[dict]:
        filter_expr = (
            f'weight.sample_time.physical_time >= "{iso_utc_start(start)}" AND '
            f'weight.sample_time.physical_time < "{iso_utc_start(end)}"'
        )
        return self.list_data_points("weight", filter_expr)


def _dedupe_sleep(points: list[dict]) -> list[dict]:
    seen: set[tuple[str, str]] = set()
    out: list[dict] = []
    for p in points:
        sleep = p.get("sleep") or {}
        interval = sleep.get("interval") or p.get("interval") or {}
        st = interval.get("startTime") or interval.get("start_time") or ""
        et = interval.get("endTime") or interval.get("end_time") or ""
        key = (st, et)
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def _rollup_steps_summary(rows: list[dict]) -> list[dict]:
    result = []
    for row in rows:
        civil = row.get("civilStartTime") or row.get("civil_start_time") or {}
        if not civil:
            interval = row.get("interval") or {}
            civil = interval.get("civilStartTime") or interval.get("civil_start_time") or {}
        d = civil.get("date") or {}
        steps_block = row.get("steps") or {}
        count = (
            row.get("countSum")
            or row.get("count_sum")
            or steps_block.get("countSum")
            or steps_block.get("count_sum")
        )
        if d and count is not None:
            result.append(
                {
                    "date": f"{d.get('year')}-{d.get('month'):02d}-{d.get('day'):02d}",
                    "steps": int(count),
                }
            )
    return sorted(result, key=lambda x: x["date"])


def _rollup_distance_km(rows: list[dict]) -> list[dict]:
    result = []
    for row in rows:
        civil = row.get("civilStartTime") or row.get("civil_start_time") or {}
        if not civil:
            interval = row.get("interval") or {}
            civil = interval.get("civilStartTime") or interval.get("civil_start_time") or {}
        d = civil.get("date") or {}
        dist_block = row.get("distance") or {}
        mm = (
            row.get("millimetersSum")
            or row.get("millimeters_sum")
            or dist_block.get("millimetersSum")
            or dist_block.get("millimeters_sum")
        )
        if d and mm is not None:
            result.append(
                {
                    "date": f"{d.get('year')}-{d.get('month'):02d}-{d.get('day'):02d}",
                    "distance_km": round(int(mm) / 1_000_000, 3),
                }
            )
    return sorted(result, key=lambda x: x["date"])


def _sleep_summary(points: list[dict]) -> list[dict]:
    lines = []
    for p in points:
        sleep = p.get("sleep") or {}
        interval = sleep.get("interval") or p.get("interval") or {}
        dur = sleep.get("duration") or p.get("duration") or {}
        minutes = dur.get("minutes") or dur.get("totalMinutes")
        if minutes is None and isinstance(dur.get("seconds"), (int, float)):
            minutes = int(dur["seconds"]) // 60
        st = interval.get("startTime") or interval.get("start_time")
        et = interval.get("endTime") or interval.get("end_time")
        if minutes is None and st and et:
            try:
                from datetime import datetime

                fmt = "%Y-%m-%dT%H:%M:%SZ"
                delta = datetime.strptime(et, fmt) - datetime.strptime(st, fmt)
                minutes = int(delta.total_seconds() // 60)
            except ValueError:
                minutes = None
        lines.append(
            {
                "start": st,
                "end": et,
                "duration_minutes": minutes,
            }
        )
    return lines


def _heart_rate_summary(points: list[dict]) -> dict[str, Any]:
    values: list[float] = []
    for p in points:
        sample = p.get("heartRate") or p.get("heart_rate") or p.get("sample") or p.get("value") or p
        for key in ("beatsPerMinute", "beats_per_minute", "bpm", "value"):
            v = sample.get(key) if isinstance(sample, dict) else None
            if isinstance(v, (int, float)):
                values.append(float(v))
                break
            if isinstance(v, str) and v.strip().isdigit():
                values.append(float(v.strip()))
                break
    if not values:
        return {"count": 0, "avg_bpm": None, "min_bpm": None, "max_bpm": None}
    return {
        "count": len(values),
        "avg_bpm": round(sum(values) / len(values), 1),
        "min_bpm": min(values),
        "max_bpm": max(values),
    }


def _weight_summary(points: list[dict]) -> list[dict]:
    out = []
    for p in points:
        sample = p.get("weight") or p.get("sample") or {}
        st_block = sample.get("sampleTime") or sample.get("sample_time") or {}
        ts = (
            sample.get("startTime")
            or sample.get("start_time")
            or (st_block.get("physicalTime") if isinstance(st_block, dict) else None)
            or (st_block.get("physical_time") if isinstance(st_block, dict) else None)
        )
        kg = sample.get("kilograms") or sample.get("weightKg") or sample.get("weight_kg")
        if kg is None:
            g = sample.get("grams") or sample.get("weightGrams")
            if isinstance(g, (int, float)):
                kg = float(g) / 1000.0
        if kg is not None:
            out.append({"time": ts, "kg": round(float(kg), 2)})
    return out


def fetch_health_bundle(
    access_token: str, start: date, end: date
) -> dict[str, Any]:
    """歩数・距離・睡眠・心拍・体重をまとめて取得（整形済み）。"""
    client = HealthClient(access_token)
    profile = client.get_profile_summary()
    steps_raw = client.daily_rollup("steps", start, end)
    dist_raw = client.daily_rollup("distance", start, end)
    sleep_raw = client.list_sleep(start, end)
    hr_raw = client.list_heart_rate(start, end)
    weight_raw = client.list_weight(start, end)

    return {
        "period": {
            "start": start.isoformat(),
            "end_exclusive": end.isoformat(),
            "display_end": (end - timedelta(days=1)).isoformat(),
        },
        "profile": profile,
        "steps_daily": _rollup_steps_summary(steps_raw),
        "distance_daily_km": _rollup_distance_km(dist_raw),
        "sleep_sessions": _sleep_summary(sleep_raw),
        "heart_rate": _heart_rate_summary(hr_raw),
        "weight_samples": _weight_summary(weight_raw),
        "raw_counts": {
            "steps_rollup": len(steps_raw),
            "distance_rollup": len(dist_raw),
            "sleep": len(sleep_raw),
            "heart_rate": len(hr_raw),
            "weight": len(weight_raw),
        },
    }