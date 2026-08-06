#!/usr/bin/env bash
# google-health-oauth-refresh.sh
# Google Health API OAuth トークンの確認・更新・再認証（gh_auth.py ラッパー）
#
# 使い方:
#   bash google-health-oauth-refresh.sh           # 有効なら再利用 / 無効ならブラウザ再認証
#   bash google-health-oauth-refresh.sh --check   # 有効性チェックのみ（更新しない）
#   bash google-health-oauth-refresh.sh --force   # token.json を捨ててブラウザで再同意
#   bash google-health-oauth-refresh.sh --refresh # アクセストークンだけ更新（refresh_token 利用）
#
# Testing モードでは refresh_token 自体が約7日で失効するため、
# 失効後は --force（ブラウザ同意）が必須です。

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
AUTH_PY="${SCRIPT_DIR}/gh_auth.py"

# Git Bash / MSYS の /c/Users/... を Windows Python が読める C:/Users/... に直す
to_win_path() {
  local p="$1"
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -m "$p"
    return 0
  fi
  if [[ "$p" =~ ^/([a-zA-Z])/(.*)$ ]]; then
    echo "${BASH_REMATCH[1]^}:/${BASH_REMATCH[2]}"
    return 0
  fi
  echo "$p"
}

usage() {
  cat <<'EOF'
Google Health OAuth トークン更新

  bash google-health-oauth-refresh.sh           # 通常: 有効なら再利用、無効なら再認証
  bash google-health-oauth-refresh.sh --check   # チェックのみ
  bash google-health-oauth-refresh.sh --refresh # アクセストークン更新のみ（refresh_token）
  bash google-health-oauth-refresh.sh --force   # 強制再認証（ブラウザ同意）
  bash google-health-oauth-refresh.sh -h        # このヘルプ
EOF
}

pick_python() {
  local candidates=()
  if [[ -n "${LOCALAPPDATA:-}" ]]; then
    candidates+=("${LOCALAPPDATA}/hermes/hermes-agent/.venv/Scripts/python.exe")
    candidates+=("${LOCALAPPDATA}/hermes/hermes-agent/.venv/Scripts/python")
  fi
  if [[ -n "${HERMES_HOME:-}" ]]; then
    candidates+=("${HERMES_HOME}/hermes-agent/.venv/bin/python")
    candidates+=("${HERMES_HOME}/hermes-agent/.venv/Scripts/python.exe")
  fi
  candidates+=("${HOME}/.hermes/hermes-agent/.venv/bin/python")
  candidates+=("python" "python3")

  local c resolved
  for c in "${candidates[@]}"; do
    if [[ "$c" == "python" || "$c" == "python3" ]]; then
      if command -v "$c" >/dev/null 2>&1; then
        echo "$c"
        return 0
      fi
    else
      resolved="$(to_win_path "$c")"
      if [[ -x "$c" || -f "$c" || -x "$resolved" || -f "$resolved" ]]; then
        # Prefer path form Windows python.exe understands
        if [[ -f "$resolved" ]]; then
          echo "$resolved"
        else
          echo "$c"
        fi
        return 0
      fi
    fi
  done
  echo "ERROR: Python が見つかりません（hermes-agent .venv または python を用意してください）" >&2
  return 1
}

if [[ ! -f "$AUTH_PY" ]]; then
  echo "ERROR: gh_auth.py が見つかりません: $AUTH_PY" >&2
  exit 1
fi

MODE="default"
case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  --check) MODE="check" ;;
  --force) MODE="force" ;;
  --refresh) MODE="refresh" ;;
  "") MODE="default" ;;
  *)
    echo "不明な引数: $1" >&2
    usage >&2
    exit 2
    ;;
esac

PYTHON="$(pick_python)" || exit 1
SKILL_ROOT_WIN="$(to_win_path "$SKILL_ROOT")"
AUTH_PY_WIN="$(to_win_path "$AUTH_PY")"
cd "$SKILL_ROOT"

run_auth() {
  # cwd は POSIX、引数パスは Windows 向けに正規化
  "$PYTHON" "$AUTH_PY_WIN" "$@"
}

echo "=== Google Health OAuth ==="
echo "skill root : $SKILL_ROOT_WIN"
echo "python     : $PYTHON"
echo "mode       : $MODE"
echo

case "$MODE" in
  check)
    run_auth --check
    exit $?
    ;;
  force)
    echo "強制再認証を開始します（ブラウザが開きます）。"
    run_auth --force
    echo
    echo "--- 確認 ---"
    run_auth --check
    exit $?
    ;;
  refresh)
    # gh_auth.py 無引数: 期限切れ access を refresh_token で更新。
    # invalid_grant 時は失敗するので --force を案内。
    set +e
    out="$(run_auth 2>&1)"
    rc=$?
    set -e
    printf '%s\n' "$out"
    if [[ $rc -ne 0 ]]; then
      echo >&2
      echo "アクセストークン更新に失敗しました。refresh_token 失効の可能性が高いです。" >&2
      echo "次を実行してください:" >&2
      echo "  bash \"$(to_win_path "$0")\" --force" >&2
      exit "$rc"
    fi
    echo
    echo "--- 確認 ---"
    run_auth --check
    exit $?
    ;;
  default)
    set +e
    check_out="$(run_auth --check 2>&1)"
    check_rc=$?
    set -e
    if [[ $check_rc -eq 0 ]]; then
      printf '%s\n' "$check_out"
      echo
      echo "トークンは有効です。再認証する必要はありません。"
      echo "強制再認証する場合: bash \"$(to_win_path "$0")\" --force"
      exit 0
    fi
    printf '%s\n' "$check_out" >&2
    echo
    echo "トークンが無効のため、ブラウザ再認証を開始します（--force 相当）。"
    run_auth --force
    echo
    echo "--- 確認 ---"
    run_auth --check
    exit $?
    ;;
esac
