"""Google Health API skill — paths, scopes, env."""

from __future__ import annotations

import os
from datetime import date, timedelta, timezone
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
CREDENTIALS_DIR = Path.home() / ".hermes" / "credentials" / "google-health"
ENV_PATH = CREDENTIALS_DIR / ".env"
TOKEN_PATH = CREDENTIALS_DIR / "token.json"

HEALTH_API_BASE = "https://health.googleapis.com/v4"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"

# googlehealth.* only — do not set include_granted_scopes (legacy Fit scope mix → 403).
SCOPES = [
    "https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly",
    "https://www.googleapis.com/auth/googlehealth.sleep.readonly",
    "https://www.googleapis.com/auth/googlehealth.health_metrics_and_measurements.readonly",
    "https://www.googleapis.com/auth/googlehealth.profile.readonly",
]

# filter name -> REST path segment under dataTypes/
DATA_TYPE_PATH: dict[str, str] = {
    "steps": "steps",
    "distance": "distance",
    "sleep": "sleep",
    "heart_rate": "heart-rate",
    "weight": "weight",
}

ROLLUP_TYPES = frozenset({"steps", "distance"})


def load_dotenv_file(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def require_env() -> tuple[str, str, str, int]:
    load_dotenv_file(ENV_PATH)
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        raise RuntimeError(
            f"GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET が未設定です。"
            f" {ENV_PATH} を作成してください（templates/env.example 参照）。"
        )
    redirect = os.getenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:8000/callback").strip()
    port = int(os.getenv("OAUTH_PORT", "8000"))
    return client_id, client_secret, redirect, port


def utc_today() -> date:
    return date.today()


def default_range(days: int = 7) -> tuple[date, date]:
    """Inclusive start, exclusive end (API range end is typically exclusive)."""
    end = utc_today()
    start = end - timedelta(days=days)
    return start, end


def civil_date(d: date) -> dict:
    return {"date": {"year": d.year, "month": d.month, "day": d.day}}


def iso_utc_start(d: date) -> str:
    return f"{d.isoformat()}T00:00:00Z"


def ensure_credentials_dir() -> None:
    CREDENTIALS_DIR.mkdir(parents=True, exist_ok=True)