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
# 1) ローカル skill → リポジトリ（__pycache__ を持ち込まない）
REPO=~/Documents/hermes-skills
SRC=~/AppData/Local/hermes/skills/productivity/google-health-api
DEST="$REPO/google-health-api"

cp -f "$SRC/SKILL.md" "$DEST/"
cp -rf "$SRC/references" "$DEST/"
cp -f "$SRC/scripts/"*.py "$DEST/scripts/"
cp -rf "$SRC/templates" "$DEST/"
find "$DEST" -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# 2) スキル説明・クイックスタートが変わったら README.md も更新

cd "$REPO"
git add google-health-api README.md
git commit -m "fix(google-health-api): <要約>"   # 例: align gh_client with Health API v4
git push origin main
```

**完了条件:** `git push` が成功し、GitHub 上の `google-health-api/SKILL.md` がローカルと一致する。

## インストール側

```bash
hermes skills install https://github.com/otsune/hermes-skills/google-health-api
```

資格情報とトークンは **リポジトリに含めない**（`~/.hermes/credentials/google-health/` のみ）。