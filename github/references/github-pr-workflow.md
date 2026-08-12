# GitHub Pull Request Workflow

PR ライフサイクルの手順書。各節は `gh` を先に、なければ `git` + `curl`。

関連:

- コミット文面: `references/conventional-commits.md`（tbaggery + cbeams + Conventional Commits）
- PR 文体: `references/pr-writing-style.md`（Google developer docs style）
- CI 失敗: `references/ci-troubleshooting.md`
- 本文テンプレ: `templates/pr-body-bugfix.md` / `templates/pr-body-feature.md`

## Prerequisites

- GitHub 認証済み（`references/github-auth.md`）
- GitHub remote のある git リポジトリ内

### Quick Auth Detection

```bash
if command -v gh &>/dev/null && gh auth status &>/dev/null; then
  AUTH="gh"
else
  AUTH="git"
  if [ -z "$GITHUB_TOKEN" ]; then
    if _hermes_env="${HERMES_HOME:-$HOME/.hermes}/.env"; [ -f "$_hermes_env" ] && grep -q "^GITHUB_TOKEN=" "$_hermes_env"; then
      GITHUB_TOKEN=$(grep "^GITHUB_TOKEN=" "$_hermes_env" | head -1 | cut -d= -f2 | tr -d '\n\r')
    fi
  fi
fi
echo "Using: $AUTH"
```

### Owner/Repo

```bash
REMOTE_URL=$(git remote get-url origin)
OWNER_REPO=$(echo "$REMOTE_URL" | sed -E 's|.*github\.com[:/]||; s|\.git$||')
OWNER=$(echo "$OWNER_REPO" | cut -d/ -f1)
REPO=$(echo "$OWNER_REPO" | cut -d/ -f2)
```

---

## 0. 書く前の品質基準（必須）

コミット・PR を生成するエージェントは、次を品質ゲートとする。

### コミット（詳細は conventional-commits.md）

| 必須 | 内容 |
|------|------|
| 形式 | `type(scope): subject`（リポジトリが非 Conventional ならその規約） |
| 件名 | ≤50文字目安、大文字始まり、末尾ピリオドなし、**命令形** |
| 空行 | 本文があるとき件名の直後に空行 |
| 本文 | **what と why**。how はコード側。72文字折り返し |
| 単純変更 | 件名1行でよい。無理に本文を盛らない |
| 禁止 | `Fixed`/`Fixes`/`Fixing`/`Updated` で始まる件名、how の作業日記 |

### PR 本文（詳細は pr-writing-style.md）

| 必須 | 内容 |
|------|------|
| What | 利用者・呼び出し側から見た変化 |
| Why | 動機・問題・方針選択 |
| Verify | レビュアーが辿れる手順 |
| トーン | 明確・簡潔・誇大でない（Google style） |
| 末尾 | `Closes #N` / `Resolves: #N` など |
| 禁止 | 「いろいろ修正」、diff の再述だけ、空の Test Plan |

テンプレを使う:

- バグ修正 → `templates/pr-body-bugfix.md`
- 機能追加 → `templates/pr-body-feature.md`

---

## 1. Branch Creation

```bash
git fetch origin
git checkout main && git pull origin main
git checkout -b feat/add-user-authentication
```

命名: `feat/` `fix/` `refactor/` `docs/` `ci/` + 短い説明。

## 2. Making Commits

ファイル変更は `write_file` / `patch`。コミットメッセージは規約ファイルに従う。

```bash
git add src/auth.py tests/test_auth.py
git commit -m "$(cat <<'EOF'
feat(auth): add JWT-based user authentication

Replace session cookies with short-lived access tokens so API
clients can authenticate without CSRF tokens.

Resolves: #42
EOF
)"
```

HEREDOC を使い、件名と本文の空行・72桁折り返しを崩さない。

## 3. Push and Create PR

```bash
git push -u origin HEAD
```

**gh:**

```bash
# 本文はテンプレを埋めたファイルから渡すと空行が安全
gh pr create \
  --title "feat(auth): add JWT-based user authentication" \
  --body-file /tmp/pr-body.md
```

Options: `--draft` `--reviewer` `--label` `--base`

**curl:** `POST /repos/$OWNER/$REPO/pulls` with `title`, `body`, `head`, `base`。draft は `"draft": true`。

## 4. Monitor CI

```bash
gh pr checks
gh pr checks --watch
```

curl は commit status + check-runs。詳細は `ci-troubleshooting.md`。

## 5. Auto-fix CI failures

1. 失敗ログ取得（`gh run view <ID> --log-failed`）
2. 原因分類（test/lint/type/build/permission/timeout）
3. `patch` / `write_file` で修正
4. 規約に沿った `fix:` コミット → push
5. 再監視。**最大3回**、超えたらユーザーへ

## 6. Merge

```bash
gh pr merge --squash --delete-branch
gh pr merge --auto --squash --delete-branch
```

curl は `PUT .../pulls/$N/merge` with `merge_method`: `squash` | `merge` | `rebase`。

squash 時は PR タイトル/本文が最終コミットに効くことが多い → **PR 側の what/why と Closes を特に丁寧に**。

## 7. コマンド早見

| Action | gh |
|--------|-----|
| List my PRs | `gh pr list --author @me` |
| Diff | `gh pr diff` |
| Comment | `gh pr comment N --body "..."` |
| Reviewer | `gh pr edit N --add-reviewer user` |
| Close | `gh pr close N` |
| Checkout PR | `gh pr checkout N` |
