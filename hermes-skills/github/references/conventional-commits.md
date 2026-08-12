# コミットメッセージ規約（Conventional Commits + 件名/本文の作法）

エージェントが `git commit` のメッセージを書くときの品質基準。
形式（type/scope）と文面作法（件名・本文）を両方満たす。

## 出典（必読要素を統合）

1. [Tim Pope — A Note About Git Commit Messages](https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html)
2. [Chris Beams — How to Write a Git Commit Message](https://cbea.ms/git-commit/)（最重要・7ルール）
3. [Conventional Commits](https://www.conventionalcommits.org/)（type/scope 接頭辞）

---

## 基本フォーマット

```
type(scope): 命令形の短い要約

本文（必要なときだけ）。what と why を書く。
how はコードに任せる。72 文字で折り返す。

Resolves: #123
See also: #456, #789
```

- 件名と本文のあいだは **必ず空行**（本文を省略する場合を除く）
- 単純な変更は **件名1行だけ**で十分（例: `docs: fix typo in README intro`）
- 文脈が必要なときだけ本文を書く

---

## Chris Beams の7ルール（件名・本文の作法）

1. **件名と本文を空行で分離する**
   - 空行がないと `git log` / `format-patch` / `shortlog` / `rebase -i` が件名と本文を区別できない
2. **件名は50文字以内**（目安。GitHub は72超で省略表示）
3. **件名は大文字始まり**
   - Conventional Commits の `type:` のあとの説明文も、英語なら Capitalize
4. **件名をピリオドで終わらせない**
5. **件名は命令形（imperative mood）**
   - OK: `Fix bug` / `Add retry` / `Remove dead code`
   - NG: `Fixed bug` / `Fixes bug` / `Fixing bug` / `More fixes`
   - 判定文: 「If applied, this commit will _＜件名＞_」が英文として通るか
   - 理由: `git merge` / `git revert` / GitHub の Merge ボタンが生成するメッセージと同じ形に揃える
6. **本文は72文字で折り返す**
   - 根拠（tbaggery）: 80カラム端末 − 左インデント4 − 右対称4 = 72
   - Git は本文を自動折り返ししない
7. **本文では what と why を書く（how はコードが説明する）**
   - 変更前の問題、変更後の振る舞い、その方針を選んだ理由
   - 副作用・非直感的な結果があれば本文に書く
   - 実装手順の逐語解説は本文に書かない（必要な how はソースコメントへ）

---

## Conventional Commits の type

| type | 使うとき | 例（命令形） |
|------|----------|--------------|
| `feat` | 新機能・新能力 | `feat(auth): add OAuth2 login flow` |
| `fix` | バグ修正 | `fix(api): handle null /users response` |
| `refactor` | 振る舞いを変えない再構成 | `refactor(db): extract query builder` |
| `docs` | ドキュメントのみ | `docs: update API usage examples` |
| `test` | テストの追加・更新 | `test(auth): cover token refresh path` |
| `ci` | CI/CD 設定 | `ci: add Python 3.12 to test matrix` |
| `chore` | メンテ・依存・ツール | `chore: upgrade pytest to 8.x` |
| `perf` | 性能改善 | `perf(search): index users.email` |
| `style` | 整形のみ | `style: run ruff format on src/` |
| `build` | ビルド系 | `build: switch setuptools to hatch` |
| `revert` | 取り消し | `revert: revert "feat(auth): add OAuth2"` |

### scope（任意）

変更領域の短い識別子: `auth`, `api`, `db`, `ui`, `cli` など。

### 破壊的変更

type の直後に `!`、または本文フッタに `BREAKING CHANGE:`:

```
feat(api)!: require bearer tokens for all endpoints

BREAKING CHANGE: API key header は無効。Bearer トークン必須。
移行: https://docs.example.com/migrate-auth
```

---

## 件名の禁止・推奨（エージェント向けチェックリスト）

生成前に必ず確認する:

- [ ] 件名 ≤ 50文字（厳しければ ≤ 72。超えたら要約し直すか分割コミット）
- [ ] 件名と本文のあいだに空行
- [ ] 命令形（Fixed/Fixes/Fixing/Added/Updated で始めない）
- [ ] 末尾ピリオドなし
- [ ] type が上表のいずれか（プロジェクトが別規約ならそれに従う）
- [ ] 本文があるなら what/why 中心、how の羅列ではない
- [ ] 本文は72文字折り返し
- [ ] 単純修正なら本文を無理に書かない

### 命令形の対訳ヒント（日本語で考えるとき）

コミット件名自体は **英語の命令形**を基本とする（Git 生態系・Conventional Commits との整合）。
日本語リポジトリで件名を日本語にする場合も、**終止形の報告ではなく「〜する」命令・原形**に揃える。

| NG（報告・過去） | OK（命令・原形） |
|------------------|------------------|
| Fixed null check | Fix null check |
| Added retry logic | Add retry logic |
| バグを修正した | ログイン失敗時のリトライを修正 |
| 更新しました | 依存関係を更新 |

---

## 本文の書き方（what / why）

```
fix(auth): preserve next URL after login

ログイン成功後に常に /dashboard へ飛ばしており、
深いリンクからの再認証が壊れていた。

?next= を優先し、未指定時のみダッシュボードへ戻す。
オープンリダイレクト防止のため同一オリジンのみ許可する。

Resolves: #42
```

- 1段落目: 何が問題だったか / 何が変わるか（what）
- 続く段落: なぜその方針か、副作用（why）
- 末尾: トラッカー参照（下記）

---

## メタデータ・Issue 参照

本文末尾（または PR 本文末尾）に置く:

```
Resolves: #123
See also: #456, #789
```

GitHub が認識するクローズ語（本文または PR に書く）:

```
Closes #42
Fixes #42
Resolves #42
Refs #42          ← 閉じない参照
Co-authored-by: Name <email@example.com>
```

Chris Beams 形式の `Resolves:` / `See also:` も併用可。**PR ではクローズ語を PR 本文末尾に置く**のが確実（squash merge 時にコミット本文が落ちることがあるため）。

---

## 良い例 / 悪い例

### 良い

```
fix: correct redirect URL after login

Preserves the ?next= parameter instead of always
redirecting to /dashboard.

Resolves: #42
```

```
feat(auth): add JWT-based user authentication

Replace session cookies with short-lived access tokens
so API clients can authenticate without CSRF tokens.

- login/register endpoints with validation
- argon2 password hashing
- refresh rotation on /token/refresh

Closes #42
```

（箇条書きは「何を入れたか」の索引。設計理由は段落で先に書く）

### 悪い

```
fixed stuff
```

```
Fixes bug.
Updated files and cleaned things up. Also refactored the utils
and changed the API a bit while I was there.
```

```
feat: added new authentication system using JWT tokens with refresh rotation and middleware
```
（長い・過去形・空行なし・why なし）

---

## プロジェクト固有規約との優先順位

1. そのリポジトリの CONTRIBUTING / commitlint 設定
2. このドキュメント（tbaggery + cbeams + Conventional Commits）
3. チームの口頭・PR テンプレ慣例

（Google developer docs style の参照階層と同じ考え方。逸脱するならリポジトリ全体で一貫させる）
