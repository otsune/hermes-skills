"""OAuth2 for Google Health API — local callback server."""

from __future__ import annotations

import json
import os
import secrets
import stat
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import httpx

from gh_config import (
    AUTH_URL,
    SCOPES,
    TOKEN_PATH,
    TOKEN_URL,
    ensure_credentials_dir,
    require_env,
)


def load_token() -> dict | None:
    if not TOKEN_PATH.is_file():
        return None
    return json.loads(TOKEN_PATH.read_text(encoding="utf-8"))


def save_token(token: dict) -> None:
    ensure_credentials_dir()
    TOKEN_PATH.write_text(json.dumps(token, indent=2), encoding="utf-8")
    if os.name != "nt":
        os.chmod(TOKEN_PATH, stat.S_IRUSR | stat.S_IWUSR)


def build_authorize_url(client_id: str, redirect_uri: str, state: str) -> str:
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{AUTH_URL}?{urlencode(params)}"


def _record_refresh_lifetime(token: dict) -> None:
    """Persist refresh-token lifetime so we can warn before it expires.

    Official Google response MAY include `refresh_token_expires_in` (seconds).
    Testing-mode refresh tokens expire ~7 days; without recording *when* we
    got it we cannot compute the absolute expiry. Always stamp the obtained
    time alongside it.
    """
    token["refresh_token_obtained_at"] = int(time.time())
    if "refresh_token_expires_in" in token:
        try:
            int(token["refresh_token_expires_in"])
        except (TypeError, ValueError):
            token.pop("refresh_token_expires_in", None)


def exchange_code(
    code: str, client_id: str, client_secret: str, redirect_uri: str
) -> dict:
    with httpx.Client(timeout=60.0) as client:
        response = client.post(
            TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": redirect_uri,
                "client_id": client_id,
                "client_secret": client_secret,
            },
        )
        response.raise_for_status()
        token = response.json()
        token["obtained_at"] = int(time.time())
        _record_refresh_lifetime(token)
        return token


def refresh_access_token(token: dict, client_id: str, client_secret: str) -> dict:
    if "refresh_token" not in token:
        raise RuntimeError("refresh_token がありません。--force で再認証してください。")
    with httpx.Client(timeout=60.0) as client:
        response = client.post(
            TOKEN_URL,
            data={
                "grant_type": "refresh_token",
                "refresh_token": token["refresh_token"],
                "client_id": client_id,
                "client_secret": client_secret,
            },
        )
        if response.status_code >= 400:
            try:
                err_body = response.json()
            except Exception:
                err_body = {}
            if err_body.get("error") == "invalid_grant":
                raise RuntimeError(
                    "refresh_token が無効です（OAuth Testing の約7日失効・取り消し・長期未使用）。"
                    " python scripts/gh_auth.py --force で再認証してください。"
                )
        response.raise_for_status()
        refreshed = response.json()
        refreshed["refresh_token"] = token.get(
            "refresh_token", refreshed.get("refresh_token")
        )
        refreshed["obtained_at"] = int(time.time())
        _record_refresh_lifetime(refreshed)
        return refreshed


def refresh_token_expiry(token: dict) -> tuple[int | None, int | None]:
    """Return (absolute_expiry_epoch, remaining_seconds) for the refresh token.

    Both values are None when the token has no lifetime info (e.g. a
    Production-mode refresh token, which Google does not attach an expiry to).
    """
    expires_in = token.get("refresh_token_expires_in")
    obtained_at = token.get("refresh_token_obtained_at")
    if expires_in is None or obtained_at is None:
        return None, None
    try:
        expires_in = int(expires_in)
        obtained_at = int(obtained_at)
    except (TypeError, ValueError):
        return None, None
    if expires_in <= 0:
        return None, None
    return obtained_at + expires_in, (obtained_at + expires_in) - int(time.time())


def is_expired(token: dict) -> bool:
    expires_in = int(token.get("expires_in", 3600))
    obtained_at = int(token.get("obtained_at", 0))
    return time.time() >= obtained_at + expires_in - 60


def get_valid_access_token() -> str:
    client_id, client_secret, _, _ = require_env()
    token = load_token()
    if not token:
        raise RuntimeError("未認証です。python scripts/gh_auth.py を実行してください。")
    if is_expired(token):
        token = refresh_access_token(token, client_id, client_secret)
        save_token(token)
    return token["access_token"]


def run_local_oauth(force: bool = False) -> None:
    if force and TOKEN_PATH.is_file():
        TOKEN_PATH.unlink()

    client_id, client_secret, redirect_uri, port = require_env()
    expected_path = urlparse(redirect_uri).path or "/callback"

    state = secrets.token_urlsafe(32)
    auth_url = build_authorize_url(client_id, redirect_uri, state)

    result: dict[str, str | None] = {"code": None, "error": None}
    done = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, _format, *_args) -> None:
            return

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != expected_path:
                self.send_error(404)
                return
            qs = parse_qs(parsed.query)
            if qs.get("error"):
                result["error"] = qs["error"][0]
            elif qs.get("code"):
                if qs.get("state", [""])[0] != state:
                    result["error"] = "state_mismatch"
                else:
                    result["code"] = qs["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            body = (
                "<html><body><h2>認証完了</h2>"
                "<p>このタブを閉じてターミナルに戻ってください。</p></body></html>"
            )
            self.wfile.write(body.encode("utf-8"))
            done.set()

    server = HTTPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    print("ブラウザで Google アカウント認証を行います。", flush=True)
    print(f"リダイレクト URI: {redirect_uri}", flush=True)
    print(f"スコープ: {', '.join(SCOPES)}", flush=True)
    webbrowser.open(auth_url)

    if not done.wait(timeout=300):
        server.shutdown()
        raise RuntimeError("認証がタイムアウトしました（300秒）。")
    server.shutdown()

    if result["error"]:
        raise RuntimeError(f"OAuth エラー: {result['error']}")
    if not result["code"]:
        raise RuntimeError("認可コードを取得できませんでした。")

    token = exchange_code(result["code"], client_id, client_secret, redirect_uri)
    save_token(token)
    print(f"トークンを保存しました: {TOKEN_PATH}", flush=True)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Google Health API OAuth")
    parser.add_argument(
        "--force", action="store_true", help="既存 token.json を削除して再認証"
    )
    parser.add_argument(
        "--check", action="store_true", help="アクセストークンが有効か確認のみ"
    )
    args = parser.parse_args()

    if args.check:
        try:
            get_valid_access_token()
            epoch, remaining = refresh_token_expiry(load_token() or {})
            if epoch is not None and remaining is not None:
                from datetime import datetime, timezone

                exp = datetime.fromtimestamp(epoch, tz=timezone.utc).strftime(
                    "%Y-%m-%d %H:%M UTC"
                )
                days = remaining // 86400
                print(f"OK: 有効なアクセストークンがあります。")
                print(f"    refresh_token 失効予定: {exp}（残り約 {days} 日）")
            else:
                print("OK: 有効なアクセストークンがあります。")
        except Exception as exc:
            print(f"NG: {exc}", file=sys.stderr)
            sys.exit(1)
        return

    if load_token() and not args.force:
        try:
            get_valid_access_token()
            print(f"既存トークンを使用します: {TOKEN_PATH}")
            print("再認証する場合は --force を付けてください。")
            return
        except Exception as exc:
            print(f"既存トークンが無効: {exc}", file=sys.stderr)

    run_local_oauth(force=args.force)


if __name__ == "__main__":
    main()