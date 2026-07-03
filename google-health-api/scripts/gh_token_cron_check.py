#!/usr/bin/env python3
"""Cron watchdog: stdout empty when token OK; Japanese alert when re-auth needed."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

_SKILL_ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    proc = subprocess.run(
        [sys.executable, str(_SKILL_ROOT / "scripts" / "gh_auth.py"), "--check"],
        cwd=_SKILL_ROOT,
        capture_output=True,
        text=True,
    )
    if proc.returncode == 0:
        return

    detail = (proc.stderr or proc.stdout or "不明なエラー").strip()
    print(
        "⚠️ Google Health OAuth — 再認証が必要です\n\n"
        "日次トークン確認に失敗しました。GCP Testing モードでは refresh_token が約7日で失効し、"
        "リフレッシュでは復旧できません。\n\n"
        "【手順】\n"
        "1. google-health-api スキルルートへ移動\n"
        "2. `python scripts/gh_auth.py --force` を実行しブラウザで再同意\n"
        "3. 完了後 `python scripts/gh_auth.py --check` が OK になることを確認\n\n"
        f"【エラー詳細】\n{detail}"
    )


if __name__ == "__main__":
    main()