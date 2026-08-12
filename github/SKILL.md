---
name: github
description: "GitHub operations umbrella: auth, repos, issues, PRs, code review, and codebase metrics. Load this for any GitHub workflow; the subsections below cover each lifecycle phase."
version: 1.1.0
author: Hermes Curator
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, git, pr, issues, code-review, repos, auth, metrics]
    related_skills: [systematic-debugging, test-driven-development, writing-plans]
---

# GitHub Operations (umbrella)

Covers the full GitHub lifecycle — authentication, repository management, issues, pull requests, code review, and codebase metrics. Load this skill first when the user mentions any GitHub workflow.

## Subskills

### `github-auth` — Authentication setup

One-time setup before using any other GitHub skill. Covers HTTPS token, SSH key, and `gh` CLI auth. Run the detection flow first wherever authentication is needed.

> Demoted from standalone skill: content preserved verbatim in `references/github-auth.md`

### `github-repo-management` — Repo lifecycle

Clone, create, fork repositories; manage remotes, settings, branch protection, secrets, releases, and GitHub Actions workflows. Covers both `gh` and `git+curl` paths.

> Demoted from standalone skill: content preserved in `references/github-repo-management.md`

### `github-issues` — Issue operations

Create, list, search, triage, label, assign, comment on, and close/reopen issues. Includes bulk operations and bug report / feature request templates.

> Demoted from standalone skill. Templates: `templates/bug-report.md`, `templates/feature-request.md`

### `github-pr-workflow` — PR lifecycle

Branch → commit → push → create PR → monitor CI → auto-fix failures → merge. Includes draft PRs, auto-merge, squash/rebase/merge method selection, and PR body templates.

コミットメッセージ・PR 本文を生成するときは、下の「品質基準」と参照ファイルを必ず適用する。

> Demoted from standalone skill: `references/github-pr-workflow.md`
> Templates: `templates/pr-body-bugfix.md`, `templates/pr-body-feature.md`
> References:
> - `references/conventional-commits.md` — tbaggery + Chris Beams 7 rules + Conventional Commits
> - `references/pr-writing-style.md` — Google developer docs style（PR 本文）
> - `references/ci-troubleshooting.md`

### `github-code-review` — Reviewing PRs and local diffs

Pre-push local diff review (Critical / Warning / Suggestion / Looks-good structure) and full PR review on GitHub: inline comments, approve / request-changes / comment verdicts.

> Demoted from standalone skill. Reference: `references/review-output-template.md`

### `codebase-inspection` — Repository metrics

`pygount`-based LOC, language breakdown, code-vs-comment ratio. Run on any repo to answer "how big is this codebase?"

> Demoted from standalone skill: content preserved in `references/codebase-inspection.md`

---

## 品質基準 — コミット / PR 文面（エージェント必須）

コミットメッセージや PR 説明を書く・直すとき、次をゲートにする。詳細は参照ファイル。

### コミット（命令形・what/why）

出典: [tbaggery](https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html) / [cbea.ms](https://cbea.ms/git-commit/) / Conventional Commits

| ルール | 内容 |
|--------|------|
| 形式 | `type(scope): subject` + 空行 + 本文（本文は任意） |
| 件名長さ | 50文字以内が目安（72超は避ける） |
| 件名形 | 大文字始まり・末尾ピリオドなし・**命令形**（`Fix` OK / `Fixed` `Fixes` NG） |
| 空行 | 本文があるとき件名直後に必須（`log` / `rebase -i` / `format-patch` が依存） |
| 本文幅 | 72文字折り返し（80桁 − 左右4） |
| 本文中身 | **what と why**。how はコードとソースコメントへ |
| 単純変更 | 件名1行で十分。無理に本文を盛らない |
| メタ | 末尾に `Resolves: #N` / `See also: #N` または `Closes #N` |

判定文: 「If applied, this commit will _＜件名＞_」が英文として通るか。

### PR 本文（明確さ・読み手優先）

出典: [Google developer documentation style guide](https://developers.google.com/style)

| ルール | 内容 |
|--------|------|
| 参照階層 | プロジェクト規約 → 本スキル → 第三者（Webster / Chicago / Microsoft） |
| Break the rules | ガイドライン。逸脱可だが文書全体で一貫 |
| 構成 | What → Why → Verify。how の作業日記にしない |
| トーン | 明確・簡潔・誇大でない。開発者向け |
| テンプレ | bugfix / feature を使い、チェックリストを空のまま出さない |

禁止の例: 件名 `fixed stuff` / 本文「いろいろ修正」/ Test plan が全部未チェックのまま提出。

---

## Common preamble (used by all subskills)

Each subskill contains its own auth-detection snippet. To avoid duplicating this boilerplate: load `references/auth-detection.md` and use it at the top of any GitHub operation so you do not have to re-derive `AUTH`, `OWNER`, `REPO`, and `GH_USER` per sub-section.

## One common pitfall

**Never operate on a GitHub remote from inside `execute_code`.** The sandboxed Python environment cannot reach GitHub directly. Use `terminal` for `git` and `gh` commands, or use Composio's `github-*` tools if a connection is active.
