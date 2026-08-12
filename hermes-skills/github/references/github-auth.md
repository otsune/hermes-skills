---
name: github-auth
description: GitHub auth setup: HTTPS tokens, SSH keys, gh CLI login.
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, authentication, git, gh-cli, ssh, setup]
    related_skills: [github-pr-workflow, github-code-review, github-issues, github-repo-management]
---

# GitHub Authentication Setup

When a user asks you to work with GitHub, run this check first:

```bash
git --version
gh --version 2>/dev/null || echo "gh not installed"
gh auth status 2>/dev/null || echo "gh not authenticated"
git config --global credential.helper 2>/dev/null || echo "no git credential helper"
```

**Decision tree:** If `gh auth status` shows authenticated → use `gh`. If `gh` is installed but not authenticated → run `gh auth login`. If `gh` is not installed → use the git-only method below.

---

## Method 1: Git-Only Authentication (No gh, No sudo)

### HTTPS with Personal Access Token

1. Create a token at **https://github.com/settings/tokens** (scopes: `repo`, `workflow`, optionally `read:org`)
2. Configure credential helper: `git config --global credential.helper store`
3. Trigger auth prompt: `git ls-remote https://github.com/<user>/<any-repo>.git`
4. Enter username + token as password.

**Alternative caches:** `cache --timeout=28800` (in-memory) or embed token in the remote URL.

**Verify:** `git ls-remote https://github.com/<user>/<any-repo>.git` completes without prompts; verify `git config --global user.name` and `user.email` are set.

### SSH Key Authentication

```bash
ssh-keygen -t ed25519 -C "your-email@example.com" -f ~/.ssh/id_ed25519 -N ""
