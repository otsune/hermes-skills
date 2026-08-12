# CI トラブルシュート早見

CI 失敗ログから原因を切り分け、修正して再 push する手順。

## ログの取り方

```bash
# gh
gh run list --branch "$(git branch --show-current)" --limit 5
gh run view <RUN_ID> --log-failed

# curl — ダウンロードして展開
curl -sL -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/$OWNER/$REPO/actions/runs/<RUN_ID>/logs" \
  -o /tmp/ci-logs.zip && unzip -o /tmp/ci-logs.zip -d /tmp/ci-logs
```

## よくある失敗パターン

### テスト失敗

**ログの兆候:**
```
FAILED tests/test_foo.py::test_bar - AssertionError
E       assert 42 == 43
ERROR tests/test_foo.py - ModuleNotFoundError
```

**手順:**
1. traceback の file:line を開く
2. ロジックバグか、期待値の陳腐化かを切り分ける
3. `ModuleNotFoundError` なら CI 依存の欠落を疑う

**典型修正:** アサーション更新 / 依存追加 / flaky のモック・リトライ

---

### Lint / フォーマット

**兆候:** `E501 line too long` / `would reformat` / ruff・black・isort の exit ≠ 0

**修正:** ローカルで formatter をかけた結果をコミットするか、該当行を手で直す。
インデントは既存ファイルに合わせる。

---

### 型チェック（mypy / pyright）

**兆候:** `incompatible type` / `Missing return statement`

**修正:** シグネチャまたは呼び出し側を直す。`# type: ignore` は最終手段（理由を添える）。

---

### ビルド / 依存解決

**兆候:** `Could not find a version` / `npm ERR! Could not resolve`

**修正:** requirements / package.json / lockfile を CI のランタイム版に合わせて更新。

---

### 権限 / 認証

**兆候:** `Resource not accessible by integration` / `403 Forbidden`

**修正:** workflow の `permissions:`、secrets の有無を確認。fork PR では secrets が来ない設計のことが多い → ユーザー判断が必要。

---

### タイムアウト

**兆候:** `The operation was canceled` / maximum execution time

**修正:** 原因ステップの性能、`timeout-minutes`、ジョブ分割。無限待ち・外部ハングを疑う。

---

### Docker

**兆候:** `COPY failed` / `failed to solve` / base image not found

**修正:** Dockerfile のパス、`.dockerignore`、base タグ。

---

## 自動修正の判断ツリー

```
CI Failed
├── Test → アサーション / 依存
├── Lint → formatter
├── Type → 型を直す
├── Build → 依存・版ピン
├── Permission → workflow（ユーザー確認）
└── Timeout → 性能調査（ユーザー確認しがち）
```

## 修正後の再実行

コミットメッセージも本スキルの規約に従う（命令形・必要なら why）:

```bash
git add <fixed_files>
git commit -m "$(cat <<'EOF'
fix: resolve CI failure in <check_name>

<短い why。ログ上の直接原因を1行で。>
EOF
)"
git push

gh pr checks --watch 2>/dev/null || true
```

自動修正ループは最大3回。それ以上はユーザーに状況を返す。
