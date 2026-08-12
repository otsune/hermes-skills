# Auth Detection（共通プリアンブル）

各 GitHub 操作の**先頭**で使う、認証経路と `AUTH` / `OWNER` / `REPO` / `GH_USER` の導出だけをまとめる。
フルセットアップ（トークン発行・SSH 鍵登録・`gh auth login` の手順）は `references/github-auth.md` に譲る。ここでは重複させない。

## 目的

- いま使える経路を 1 回判定する（`gh` / HTTPS token+curl / SSH / なし）
- 以降の節が参照する変数を揃える
- 未認証ならセットアップへ誘導して止める（推測でトークンを捏造しない）

## 変数一覧

| 変数 | 意味 |
|------|------|
| `AUTH` | 操作経路。慣例値: `gh` / `git`（curl+token 含む） / `none` |
| `GH_USER` | 認証済み GitHub ユーザー（login） |
| `OWNER` | カレント repo の owner（origin が github.com のとき） |
| `REPO` | カレント repo 名 |
| `OWNER_REPO` | `owner/repo`（任意・便利用） |
| `GITHUB_TOKEN` | curl 経路用 PAT（`AUTH=git` のとき。ログに出さない） |

サブスキルによっては `AUTH` の代わりに `GH_AUTH_METHOD`（`gh` / `curl` / `none`）を使う。意味は同型。

## 1. 最短チェック（まずこれ）

```bash
git --version
gh --version 2>/dev/null || echo "gh not installed"
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
```

任意の追加確認:

```bash
# gh が生きていれば user / カレント repo
gh api user --jq '.login' 2>/dev/null
gh repo view --json nameWithOwner -q .nameWithOwner 2>/dev/null

# SSH 経路の有無（対話なし）
ssh -o BatchMode=yes -o ConnectTimeout=5 -T git@github.com 2>&1 | head -5

# HTTPS credential store の有無（中身は表示しない）
test -f ~/.git-credentials && grep -q 'github.com' ~/.git-credentials \
  && echo "git-credentials: present" || echo "git-credentials: absent"
```

## 2. 3 経路の判定（セットアップはしない）

優先順は **gh CLI → HTTPS token（env / .env / credential store）→ SSH**。
「使えるか」だけ見る。直せない・未設定なら `AUTH=none`。

| 経路 | 生きている条件（目安） | このプリアンブルでの扱い |
|------|------------------------|---------------------------|
| **gh CLI** | `command -v gh` かつ `gh auth status` 成功 | `AUTH=gh`。API も git も `gh` 優先 |
| **HTTPS token** | `GITHUB_TOKEN`、または `HERMES_HOME/.env` の `GITHUB_TOKEN=`、または `~/.git-credentials` の github.com | `AUTH=git`（curl + git HTTPS）。トークンをログ・コミットに出さない |
| **SSH key** | `ssh -T git@github.com` が成功相当 / `~/.ssh/id_*.pub` ありで GitHub に登録済み | git の remote が `git@github.com:` なら clone/push に使える。REST は別途 token か gh が必要 |
| **なし** | 上記すべて失敗 | `AUTH=none` → `references/github-auth.md` へ |

補足:

- SSH だけ通っていても Issues/PR API は叩けないことが多い → API 作業なら gh か token を要求する。
- `gh` が入っているが未ログイン → セットアップは github-auth。ここでは `AUTH=none` 扱いでよい（勝手に `gh auth login` を走らせない／ヘッドレスでは特に）。

## 3. 標準導出スクリプト（コピペ用）

各サブスキル先頭でこれを一度走らせ、以降は変数だけ使う。

```bash
# --- AUTH / token ---
AUTH="none"
GITHUB_TOKEN="${GITHUB_TOKEN:-}"

if command -v gh &>/dev/null && gh auth status &>/dev/null 2>&1; then
  AUTH="gh"
else
  if [ -z "$GITHUB_TOKEN" ]; then
    if _hermes_env="${HERMES_HOME:-$HOME/.hermes}/.env"; \
       [ -f "$_hermes_env" ] && grep -q "^GITHUB_TOKEN=" "$_hermes_env" 2>/dev/null; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" "$_hermes_env" | head -1 | cut -d= -f2- | tr -d '\n\r')
    elif grep -q "github.com" ~/.git-credentials 2>/dev/null; then
      # 抽出ヘルパがある環境のみ。無ければ手で GITHUB_TOKEN を export
      _tok_helper="${HERMES_HOME:-$HOME/.hermes}/skills/github/github-auth/scripts/git-credential-token.py"
      if [ -f "$_tok_helper" ]; then
        GITHUB_TOKEN=$(uv run python3 "$_tok_helper" 2>/dev/null \
          || python3 "$_tok_helper" 2>/dev/null || true)
      fi
    fi
  fi
  if [ -n "$GITHUB_TOKEN" ]; then
    AUTH="git"
  fi
fi

# --- GH_USER ---
GH_USER=""
if [ "$AUTH" = "gh" ]; then
  GH_USER=$(gh api user --jq '.login' 2>/dev/null)
elif [ -n "$GITHUB_TOKEN" ]; then
  GH_USER=$(curl -s -H "Authorization: Bearer $GITHUB_TOKEN" \
    -H "Accept: application/vnd.github+json" \
    https://api.github.com/user \
    | python3 -c "import sys,json; print(json.load(sys.stdin).get('login',''))" 2>/dev/null)
fi

# --- OWNER / REPO（github.com の origin があるときだけ）---
OWNER=""; REPO=""; OWNER_REPO=""
REMOTE_URL=$(git remote get-url origin 2>/dev/null || true)
if [ -n "$REMOTE_URL" ] && echo "$REMOTE_URL" | grep -q "github.com"; then
  OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
  OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
  REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
fi

# --- サマリ（トークンは出さない）---
echo "AUTH=$AUTH"
[ -n "$GH_USER" ] && echo "GH_USER=$GH_USER"
[ -n "$OWNER_REPO" ] && echo "OWNER_REPO=$OWNER_REPO" && echo "OWNER=$OWNER REPO=$REPO"
if [ "$AUTH" = "none" ]; then
  echo "Not authenticated — load references/github-auth.md and set up first"
fi

export AUTH GITHUB_TOKEN GH_USER OWNER REPO OWNER_REPO
```

### gh だけで十分なときの短縮形

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
  GH_USER=$(gh api user --jq '.login')
  # カレントが GitHub repo なら:
  # OWNER_REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
  # OWNER=${OWNER_REPO%/*}; REPO=${OWNER_REPO#*/}
else
  AUTH="git"   # または上のフル判定へフォールバック
fi
```

## 4. 判定後の使い分け

| `AUTH` | git 操作 | GitHub API |
|--------|----------|------------|
| `gh` | `gh` / `git`（`gh auth setup-git` 済み想定） | `gh api ...` |
| `git` | `git` + credential / token URL | `curl -H "Authorization: Bearer $GITHUB_TOKEN"` |
| `none` | 作業中止。github-auth へ | 同上 |

共通禁止:

- **`execute_code` から GitHub remote / API を叩かない**（サンドボックスから届かない）。`terminal` か Composio の github ツールを使う。
- トークン・`Authorization` ヘッダをコミット・PR 本文・kanban コメント・ログに残さない。
- `OWNER`/`REPO` が空のまま `/repos/$OWNER/$REPO` を呼ばない（先に remote または明示指定）。

## 5. 失敗時の分岐（セットアップ本体は書かない）

| 症状 | ここでの対応 |
|------|----------------|
| `AUTH=none` | `references/github-auth.md` の Detection → 該当 Method へ |
| `gh` あり・未ログイン | 同上 Method 2（対話 or token login） |
| token 期限切れ / 403 | 再発行は github-auth。古い credential を捨ててから再導出 |
| SSH のみ・API 必要 | token か gh を追加で用意するよう案内 |
| `OWNER`/`REPO` 空 | `git remote -v` を確認。GitHub 外 remote なら引数で owner/repo を受け取る |

## 関連

- フル認証セットアップ: `references/github-auth.md`
- 利用側の例: `references/github-pr-workflow.md` / `references/github-repo-management.md` / `references/github-issues.md`
