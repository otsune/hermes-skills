#!/usr/bin/env python3
"""Cron watchdog: stdout empty on OK; warns before / alerts after re-auth needed.

Two-tier behavior driven by `refresh_token_expires_in` (official Google field):
  - refresh token still valid but expiring within WARN_DAYS -> warning notice
  - access token invalid OR refresh token already expired -> re-auth alert
"""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from gh_auth import load_token, refresh_token_expiry  # noqa: E402

# Warn this many days before the refresh token expires (Testing mode ~7d).
WARN_DAYS = 2

# Skill root = parent of scripts/ (where `python scripts/gh_auth.py` must be run).
_SKILL_ROOT = _SCRIPT_DIR.parent


def _fmt_expiry(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _reauth_steps(*, force: bool = True, include_check: bool = True) -> str:
    """Point users at the named oauth-refresh wrapper (not raw gh_auth.py)."""
    root = _SKILL_ROOT
    root_win = str(root)
    root_bash = root.as_posix()
    sh_skill_path = _SCRIPT_DIR / "google-health-oauth-refresh.sh"
    sh_skill = sh_skill_path.as_posix()
    sh_skill_win = str(sh_skill_path)
    sh_hermes = (
        Path(os.environ["LOCALAPPDATA"]) / "hermes" / "scripts" / "google-health-oauth-refresh.sh"
        if os.name == "nt" and os.environ.get("LOCALAPPDATA")
        else Path.home() / ".hermes" / "scripts" / "google-health-oauth-refresh.sh"
    )
    sh_hermes_s = sh_hermes.as_posix()
    cmd_skill = str(_SCRIPT_DIR / "google-health-oauth-refresh.cmd")

    # Windows: Git Bash フルパス（PowerShell では Program` Files でスペースをエスケープ）
    git_bash = r"C:\Program Files\Git\bin\bash.exe"
    git_bash_ps = r"C:\Program` Files\Git\bin\bash.exe"

    if force:
        flag = " --force"
        title = "【手順】トークン更新スクリプトを実行（ブラウザ再同意）"
    else:
        flag = ""
        title = "【手順】トークン更新スクリプトを実行（初回認証）"

    lines = [title, ""]

    if os.name == "nt":
        # ユーザーがコピーしやすい PowerShell 1 行（指定形式）
        lines.extend(
            [
                "推奨（PowerShell でそのまま実行）:",
                f"  {git_bash_ps} {sh_skill_win}{flag}",
                "",
                "cmd / 引用符付き:",
                f'  "{git_bash}" "{sh_skill_win}"{flag}',
                "",
                "cmd ラッパー / ダブルクリック向け:",
                f'  "{cmd_skill}"{flag}',
            ]
        )
    else:
        lines.extend(
            [
                "推奨（スキル直下の本体）:",
                f'  bash "{sh_skill}"{flag}',
                "",
                "ショートカット（hermes/scripts）:",
                f'  bash "{sh_hermes_s}"{flag}',
            ]
        )

    if include_check:
        if os.name == "nt":
            lines.extend(
                [
                    "",
                    "確認のみ（PowerShell）:",
                    f"  {git_bash_ps} {sh_skill_win} --check",
                ]
            )
        else:
            lines.extend(
                [
                    "",
                    "確認のみ:",
                    f'  bash "{sh_skill}" --check',
                ]
            )
    lines.extend(
        [
            "",
            "※ Testing モードでは refresh_token が約7日で失効し、失効後は --force が必須です。",
            f"※ スキルルート: `{root_win}`（`{root_bash}`）",
            "※ 内部では `scripts/gh_auth.py` を呼び出します。",
        ]
    )
    return "\n".join(lines)


def _check() -> str | None:
    """Return a message if attention is needed, else None."""
    token = load_token()
    if not token:
        return (
            "⚠️ Google Health OAuth — 未認証です\n\n"
            "初回認証が必要です。\n\n"
            + _reauth_steps(force=False, include_check=True)
        )

    # Access token still usable? (auto-refreshes if merely expired)
    proc = subprocess.run(
        [sys.executable, str(_SCRIPT_DIR / "gh_auth.py"), "--check"],
        cwd=str(_SKILL_ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "不明なエラー").strip()
        return (
            "⚠️ Google Health OAuth — 再認証が必要です\n\n"
            "アクセストークンの更新（リフレッシュ）に失敗しました。GCP Testing モードでは "
            "refresh_token が約7日で失効し、リフレッシュでは復旧できません。\n\n"
            f"{_reauth_steps(force=True, include_check=True)}\n\n"
            f"【エラー詳細】\n{detail}"
        )

    # Access token OK — but is the refresh token about to expire?
    epoch, remaining = refresh_token_expiry(token)
    if epoch is None:
        # No lifetime info (Production-mode token): nothing to warn about.
        return None
    if remaining <= 0:
        return (
            "⚠️ Google Health OAuth — 再認証が必要です\n\n"
            "refresh_token の有効期限が切れました（GCP Testing モードの約7日失効）。\n"
            "リフレッシュでは復旧できないため、以下で再認証してください。\n\n"
            + _reauth_steps(force=True, include_check=True)
        )
    if remaining <= WARN_DAYS * 86400:
        days = remaining // 86400
        hours = (remaining % 86400) // 3600
        return (
            "🔔 Google Health OAuth — まもなく再認証が必要です\n\n"
            f"refresh_token の有効期限が迫っています（残り約 {days} 日 {hours} 時間、"
            f"失効予定: {_fmt_expiry(epoch)}）。\n"
            "GCP Testing モードでは失効後にリフレッシュ不可となるため、余裕を持って再認証を。\n\n"
            f"{_reauth_steps(force=True, include_check=True)}\n\n"
            "※ 本番公開（In Production）へ移行すると refresh_token は6ヶ月未使用時のみ失効になり、"
            "この再認証頻度を大幅に下げられます。"
        )
    return None


def main() -> None:
    msg = _check()
    if msg:
        print(msg)


if __name__ == "__main__":
    main()
