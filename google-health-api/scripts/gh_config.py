"""Google Health API skill — paths, scopes, env / OAuth client JSON."""

from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

SKILL_ROOT = Path(__file__).resolve().parent.parent


def get_hermes_home() -> Path:
    """Hermes 標準: $HERMES_HOME → Windows %LOCALAPPDATA%\\hermes → ~/.hermes."""
    raw = os.environ.get("HERMES_HOME", "").strip()
    if raw:
        return Path(raw).expanduser()
    local_app = os.environ.get("LOCALAPPDATA", "").strip()
    if sys.platform == "win32" and local_app:
        local_hermes = Path(local_app) / "hermes"
        if local_hermes.is_dir():
            return local_hermes
    return Path.home() / ".hermes"


HERMES_HOME = get_hermes_home()
HERMES_ENV_PATH = HERMES_HOME / ".env"
CREDENTIALS_DIR = HERMES_HOME / "credentials" / "google-health"
# 後方互換: Hermes .env に無いキーだけ credentials/google-health/.env から補完
ENV_PATH = CREDENTIALS_DIR / ".env"
TOKEN_PATH = CREDENTIALS_DIR / "token.json"

OAUTH_CLIENT_JSON_NAMES = (
    "credentials.json",
    "client_secret.json",
    "oauth_client.json",
)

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


def resolve_existing_file(raw: str) -> Path | None:
    """Resolve a user-supplied path (incl. /c/Users/... on Git Bash) if it exists."""
    normalized = raw.strip()
    if not normalized:
        return None
    candidates: list[Path] = [Path(normalized).expanduser()]
    posix = normalized.replace("\\", "/")
    if (
        len(posix) > 3
        and posix[0] == "/"
        and posix[1].isalpha()
        and posix[2] == "/"
    ):
        drive = posix[1].upper()
        rest = posix[3:]
        candidates.append(Path(f"{drive}:/{rest}"))
    for path in candidates:
        try:
            if path.is_file():
                return path
        except OSError:
            continue
    return None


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


def port_from_redirect_uri(redirect_uri: str) -> int:
    parsed = urlparse(redirect_uri)
    if parsed.port is not None:
        return parsed.port
    if parsed.scheme == "https":
        return 443
    return 80


def parse_google_oauth_client_json(data: object) -> dict[str, object]:
    if not isinstance(data, dict):
        raise ValueError("OAuth クライアント JSON のルートはオブジェクトである必要があります。")
    for section in ("web", "installed"):
        block = data.get(section)
        if isinstance(block, dict):
            return block
    raise ValueError(
        "OAuth クライアント JSON に 'web' または 'installed' セクションがありません。"
    )


def discover_oauth_client_json() -> Path | None:
    explicit = os.environ.get("GOOGLE_OAUTH_CLIENT_JSON", "").strip()
    if explicit:
        path = resolve_existing_file(explicit)
        if path is not None:
            return path
        raise RuntimeError(f"GOOGLE_OAUTH_CLIENT_JSON のファイルが見つかりません: {explicit}")

    if not CREDENTIALS_DIR.is_dir():
        return None

    for name in OAUTH_CLIENT_JSON_NAMES:
        candidate = CREDENTIALS_DIR / name
        if candidate.is_file():
            return candidate

    downloads = sorted(
        CREDENTIALS_DIR.glob("client_secret_*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if downloads:
        return downloads[0]
    return None


def load_oauth_client_json(path: Path) -> None:
    raw = json.loads(path.read_text(encoding="utf-8"))
    block = parse_google_oauth_client_json(raw)
    client_id = str(block.get("client_id", "")).strip()
    client_secret = str(block.get("client_secret", "")).strip()
    redirect_uris = block.get("redirect_uris")
    if client_id and not os.environ.get("GOOGLE_CLIENT_ID"):
        os.environ["GOOGLE_CLIENT_ID"] = client_id
    if client_secret and not os.environ.get("GOOGLE_CLIENT_SECRET"):
        os.environ["GOOGLE_CLIENT_SECRET"] = client_secret
    if (
        isinstance(redirect_uris, list)
        and redirect_uris
        and not os.environ.get("GOOGLE_REDIRECT_URI")
    ):
        first = str(redirect_uris[0]).strip()
        if first:
            os.environ["GOOGLE_REDIRECT_URI"] = first


def load_credentials() -> Path | None:
    """Hermes 標準 .env → credentials/.env（補完）→ OAuth client JSON。"""
    load_dotenv_file(HERMES_ENV_PATH)
    load_dotenv_file(ENV_PATH)
    json_path = discover_oauth_client_json()
    if json_path is not None:
        load_oauth_client_json(json_path)
    return json_path


def require_env() -> tuple[str, str, str, int]:
    load_credentials()
    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        raise RuntimeError(
            "GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET が未設定です。"
            f" Hermes 標準: {HERMES_ENV_PATH}（`hermes config env-path`）、"
            f"または {CREDENTIALS_DIR}/client_secret_*.json、"
            "GOOGLE_OAUTH_CLIENT_JSON を設定してください。"
        )
    redirect = os.getenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:8000/callback").strip()
    if os.getenv("OAUTH_PORT"):
        port = int(os.getenv("OAUTH_PORT", "8000"))
    else:
        port = port_from_redirect_uri(redirect)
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