# otsune/hermes-skills への公開手順

この skill の正本は GitHub: https://github.com/otsune/hermes-skills/tree/main/google-health-api

## リポジトリの形

`hermes-skills` は **カテゴリサブフォルダなし**で、リポジトリ直下に `<skill-name>/` を置く（`productivity/` は Hermes ローカル側の配置のみ）。

```
hermes-skills/
├── README.md          # install URL と一覧表を更新
├── google-health-api/
│   ├── SKILL.md
│   ├── references/
│   ├── scripts/
│   └── templates/
└── （他スキル）
```

## 同期レシピ（Windows / git-bash）

```bash
# 1) ローカル skill → リポジトリ
REPO=~/Documents/hermes-skills   # clone 先
SRC=~/AppData/Local/hermes/skills/productivity/google-health-api
rm -rf "$REPO/google-health-api"
cp -r "$SRC" "$REPO/google-health-api"

# 2) README に行が無ければ追加:
# hermes skills install https://github.com/otsune/hermes-skills/google-health-api

cd "$REPO"
git add google-health-api README.md
git commit -m "feat(skills): update google-health-api"
git push origin main
```

**完了条件:** `git push` が成功し、GitHub 上の `google-health-api/SKILL.md` がローカルと一致する。

## インストール側

```bash
hermes skills install https://github.com/otsune/hermes-skills/google-health-api
```

資格情報とトークンは **リポジトリに含めない**（`~/.hermes/credentials/google-health/` のみ）。