---
name: github-repo-management
description: Clone/create/fork repos; manage remotes, releases, secrets, settings.
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, repository-management, git, releases, secrets, configuration]
    related_skills: [github-auth, github-pr-workflow, github-issues, codebase-inspection]
---

# GitHub Repository Management

## 1. Cloning Repositories (pure git)

```bash
git clone https://github.com/owner/repo-name.git
git clone --depth 1 https://github.com/owner/repo-name.git
git clone --branch develop https://github.com/owner/repo-name.git

# With gh (shortcut):
gh repo clone owner/repo-name
```

## 2. Creating Repositories

**With gh:**
```bash
gh repo create my-new-project --public --clone
gh repo create my-new-project --private --description "A useful tool" --license MIT --clone
gh repo create my-org/my-new-project --public --clone
```

**With git + curl:**
```bash
curl -s -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/user/repos \
  -d '{"name":"my-new-project","description":"A useful tool","private":false,"auto_init":true,"license_template":"mit"}'
```

## 3. Forking Repositories

```bash
gh repo fork owner/repo-name --clone

# git+curl equivalent:
curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/owner/repo-name/forks
sleep 3
git clone https://github.com/$GH_USER/repo-name.git
cd repo-name
git remote add upstream https://github.com/owner/repo-name.git
```

Keeping a fork in sync:
```bash
git fetch upstream && git checkout main && git merge upstream/main && git push origin main
gh repo sync $GH_USER/repo-name
```

## 4. Repository Settings

```bash
gh repo edit --description "Updated" --visibility public --enable-issues=true --default-branch main
```

```bash
# With curl:
curl -s -X PATCH -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO \
  -d '{"description":"Updated","has_issues":true,"allow_auto_merge":true}'
```

## 5. Branch Protection

```bash
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection

curl -s -X PUT -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/branches/main/protection \
  -d '{"required_status_checks":{"strict":true,"contexts":["ci/test","ci/lint"]},"required_pull_request_reviews":{"required_approving_review_count":1}}'
```

## 6. Secrets Management

```bash
gh secret set API_KEY --body "your-secret-value"
gh secret list

# With curl requires NaCl encryption (prefer gh)
```

## 7. Releases

```bash
gh release create v1.0.0 --title "v1.0.0" --generate-notes
gh release create v2.0.0-rc1 --draft --prerelease --generate-notes
```

```bash
# With curl:
curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/releases \
  -d '{"tag_name":"v1.0.0","name":"v1.0.0","body":"## Changelog\n- Feature A\n- Bug fix B","draft":false}'
```

## 8. GitHub Actions Workflows

```bash
gh workflow list
gh run list --limit 10
gh run view <RUN_ID>
gh run view <RUN_ID> --log-failed
gh run rerun <RUN_ID>
```

```bash
# With curl:
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/workflows

curl -s -X POST -H "Authorization: token $GITHUB_TOKEN" \
  https://api.github.com/repos/$OWNER/$REPO/actions/runs/$RUN_ID/rerun
```
