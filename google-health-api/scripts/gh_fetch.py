#!/usr/bin/env python3
"""Fetch Google Health data (steps, distance, sleep, heart rate, weight)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import httpx

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from gh_auth import get_valid_access_token, run_local_oauth, load_token
from gh_client import HealthClient, fetch_health_bundle
from gh_config import DATA_TYPE_PATH, default_range


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Google Health API — 歩数・距離・睡眠・心拍・体重"
    )
    parser.add_argument("--days", type=int, default=7, help="過去 N 日（デフォルト 7）")
    parser.add_argument(
        "--type",
        choices=sorted(DATA_TYPE_PATH.keys()),
        help="単一データ型のみ（未指定時はまとめて取得）",
    )
    parser.add_argument("--pretty", action="store_true", help="JSON を整形して出力")
    parser.add_argument(
        "--auth",
        action="store_true",
        help="未認証なら OAuth を実行してから取得",
    )
    args = parser.parse_args()

    if args.auth and not load_token():
        run_local_oauth()

    try:
        token = get_valid_access_token()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        if "gh_auth.py --force" in str(exc) or "未認証" in str(exc):
            print("ヒント: python scripts/gh_auth.py --force", file=sys.stderr)
        else:
            print("ヒント: python scripts/gh_auth.py", file=sys.stderr)
        sys.exit(1)

    start, end = default_range(args.days)
    client = HealthClient(token)

    try:
        if args.type:
            payload = _fetch_single(client, args.type, start, end)
        else:
            payload = fetch_health_bundle(token, start, end)
    except httpx.HTTPStatusError as exc:
        print(
            f"API エラー {exc.response.status_code}: {exc.response.text}",
            file=sys.stderr,
        )
        if exc.response.status_code == 403:
            print(
                "403: スコープ・テストユーザー・token を確認。"
                " references/setup-gcp.md を参照。",
                file=sys.stderr,
            )
        sys.exit(2)

    indent = 2 if args.pretty else None
    print(json.dumps(payload, ensure_ascii=False, indent=indent))


def _fetch_single(
    client: HealthClient, data_type: str, start, end
) -> dict:
    if data_type in ("steps", "distance"):
        raw = client.daily_rollup(data_type, start, end)
        return {"type": data_type, "rollupDataPoints": raw}
    if data_type == "sleep":
        return {"type": "sleep", "dataPoints": client.list_sleep(start, end)}
    if data_type == "heart_rate":
        return {"type": "heart_rate", "dataPoints": client.list_heart_rate(start, end)}
    if data_type == "weight":
        return {"type": "weight", "dataPoints": client.list_weight(start, end)}
    raise SystemExit(f"未対応: {data_type}")


if __name__ == "__main__":
    main()