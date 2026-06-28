#!/usr/bin/env python3
"""Ad-hoc verify gh_config credentials resolution (not a CI suite)."""
from __future__ import annotations

import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import gh_config  # noqa: E402


def main() -> int:
    print("hermes_home:", gh_config.HERMES_HOME)
    print("hermes_env:", gh_config.HERMES_ENV_PATH, "exists=", gh_config.HERMES_ENV_PATH.is_file())
    print("credentials_dir:", gh_config.CREDENTIALS_DIR)
    print("token_path:", gh_config.TOKEN_PATH, "exists=", gh_config.TOKEN_PATH.is_file())
    try:
        _cid, _sec, redir, port = gh_config.require_env()
        print("require_env: OK")
        print("redirect_uri:", redir)
        print("oauth_port:", port)
    except Exception as exc:
        print("require_env: FAILED", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())