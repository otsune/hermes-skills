# Writer プロファイル再現手順

Hermes Agent の `writer` プロファイルが日本語執筆で必須とするスキル4種を、別環境のユーザーが再現する手順。各スキルの GitHub URL は [README](../README.md) の「Writer プロファイル再現（日本語執筆スキル郡）」を参照。

## 1. スキルの導入

Hermes Agent で個別に導入する。

```bash
# 収録スキル（otsune/hermes-skills）
hermes skills install https://github.com/otsune/hermes-skills/japanese-tech-writing
hermes skills install https://github.com/otsune/hermes-skills/cognitive-rhythm-writing

# 外部スキル（各作者リポジトリ）
hermes skills install https://github.com/coji/natural-japanese        # skills/natural-japanese/ を導入
hermes skills install https://github.com/iKora128/stop-ai-slop-jp
```

Codex で使う場合は `gh skill` で導入する。

```shell
gh skill install otsune/hermes-skills japanese-tech-writing --agent codex --scope user
gh skill install otsune/hermes-skills cognitive-rhythm-writing --agent codex --scope user
```

## 2. SOUL の必須スキル宣言

プロファイルの `SOUL.md` に次の必須スキルブロックを追加する。執筆タスク着手前に必ず `skill_view` で全文を読み込む。

```markdown
## Required skills

日本語の**執筆・編集・レビュー・推敲**では、次のスキルを必須とする。スキルを読まずに日本語原稿を仕上げてはならない。

### 執筆パイプライン（この順）

1. **構造・規範** — `japanese-tech-writing`
   着手前に `skill_view(name='japanese-tech-writing')` で全文を読み、整形・段落構成・論証・空句排除などの規範に従う。

2. **認知リズム** — `cognitive-rhythm-writing`
   続けて `skill_view(name='cognitive-rhythm-writing')` で全文を読み、観察→逡巡→断定→再観察の緩急と未回収の緊張の管理を適用する。本スキルは `japanese-tech-writing` と併用する前提である。

3. **文書タイプ照合・機械検査** — `natural-japanese`
   `skill_view(name='natural-japanese')` で全文を読み、該当する文書タイプの型と `lint.py`・`outline.py`・`terms.py` による検査を適用する。検出結果は修正命令ではなく、文脈で採否を決めるレビュー対象として扱う。
   `japanese-tech-writing` の整形・見出し・段落規範と `cognitive-rhythm-writing` の緩急設計を優先し、本スキルで上書きしない。`semantic.py` は実験機能のため、ユーザーが明示した場合を除いて実行しない。

4. **AI臭除去** — `stop-ai-slop-jp`
   `skill_view(name='stop-ai-slop-jp')` で全文を読み、手順・チェックリストに従って下書きを直す。表面修正だけでなく、主体・主張・構造まで含めて適用する。
```

## 3. 依存関係の注意

- `cognitive-rhythm-writing` は `japanese-tech-writing` を必須の併用スキルとして参照するため、**必ず両方を導入**する。
- `natural-japanese` は `coji/natural-japanese` の `skills/natural-japanese/` サブディレクトリにSKILL.mdがある。リポジトリルート直下ではなくサブディレクトリを導入対象にすること。
