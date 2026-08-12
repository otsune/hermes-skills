# Codebase Inspection（pygount）

リポジトリの「どれくらい大きいか」を、LOC・言語別構成・コード vs コメント比で答える手順。
umbrella の `codebase-inspection` サブスキル用。standalone 時代の内容をここに集約した。

## いつ使うか

- LOC（行数）を聞かれた
- 言語別の内訳が欲しい
- コードベースの規模・構成を知りたい
- コード vs コメント比が欲しい
- 「このリポジトリはどれくらい大きい？」一般質問

## 前提

```bash
# 未インストールなら
pip install --break-system-packages pygount 2>/dev/null || pip install pygount
# または: uv pip install pygount / pipx install pygount
command -v pygount || python3 -m pygount --help
```

## 1. 基本サマリ（いちばん使う）

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**必須:** `--folders-to-skip` で依存・ビルドディレクトリを除外する。無いと node_modules 等を辿って極端に遅いかハングする。

`pygount --format=summary <repo>` でも可（`<repo>` にパスを渡す）。

## 2. プロジェクト種別ごとの除外例

```bash
# Python
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript / TypeScript
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# 汎用（迷ったらこれ）
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## 3. 言語で絞る

```bash
# Python のみ
pygount --suffix=py --format=summary .

# Python + YAML
pygount --suffix=py,yaml,yml --format=summary .
```

## 4. ファイル単位・上位 N

```bash
# デフォルトはファイル別
pygount --folders-to-skip=".git,node_modules,venv" .

# コード行数の多い順 top 20
pygount --folders-to-skip=".git,node_modules,venv" . \
  | sort -t$'\t' -k1 -nr | head -20
```

## 5. 出力形式

```bash
# サマリ表（推奨・人間向け）
pygount --format=summary .

# JSON（プログラム向け）
pygount --format=json .

# 標準エラーを捨ててパイプしやすく
pygount --format=summary . 2>/dev/null
```

## 6. 結果の読み方

サマリ列の意味:

| 列 | 意味 |
|----|------|
| Language | 検出された言語 |
| Files | その言語のファイル数 |
| Code | 実コード行（実行・宣言） |
| Comment | コメント / ドキュメント行 |
| % | 全体に対する割合 |

疑似言語（集計ノイズ）:

- `__empty__` — 空ファイル
- `__binary__` — バイナリ
- `__generated__` — 自動生成（ヒューリスティック）
- `__duplicate__` — 同一内容の重複
- `__unknown__` — 未認識

### 「どれくらい大きい？」への答え方

1. 上記サマリを 1 回取る（必ず folders-to-skip 付き）。
2. 報告は次の順が読みやすい:
   - **合計 Code 行**（本体サイズの主指標）
   - **言語上位 3〜5**（Files / Code / Comment / %）
   - **Comment 比** ≈ `Comment / (Code + Comment)`（ドキュメント厚みの目安）
   - 必要なら `__generated__` / `vendor` 相当を「本体から除外した」と一言
3. Markdown は Code=0・ほぼ Comment 扱いになるので、docs 比率を語るときはその前提を書く。
4. 巨大 monorepo は `--suffix` で言語を切るか、サブディレクトリを指定してから全体を推定する。

例（口頭テンプレ）:

> 本体はおおよそ Code X 行。主言語は A (Y%) / B (Z%)。コメント比は約 C%。生成物・依存は除外済み。

## 落とし穴

1. **`.git` / `node_modules` / `venv` を必ず除外** — 無いと数分〜ハング。
2. **Markdown の Code は 0** — 本文は Comment 扱い。仕様。
3. **JSON の Code は控えめ** — 正確な行数が要るなら `wc -l` を併用。
4. **巨大 monorepo** — 全走査より `--suffix` やサブパス指定が先。
5. **`execute_code` サンドボックスから GitHub を叩かない** — 計測はローカル clone に対して `terminal` で。

## 関連

- リポジトリ取得・clone: `references/github-repo-management.md`
- 認証が先に要る操作: `references/auth-detection.md` → セットアップ本体は `references/github-auth.md`
