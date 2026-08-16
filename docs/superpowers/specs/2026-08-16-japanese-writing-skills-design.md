# 日本語文章スキル公開リポジトリの設計

## 目的

既存の `japanese-tech-writing` と `cognitive-rhythm-writing` を、Agent Skills規約に準拠した再利用可能なスキルとして公開する。

公開先は `otsune/japanese-writing-skills` とし、GitHub上の公開リポジトリとして配布する。

## リポジトリ構成

リポジトリ直下に利用者向けの `README.md` と `LICENSE` を置く。

各スキルは独立したディレクトリに置き、それぞれに必須の `SKILL.md` と推奨メタデータの `agents/openai.yaml` を含める。

```text
japanese-writing-skills/
├── README.md
├── LICENSE
├── japanese-tech-writing/
│   ├── SKILL.md
│   └── agents/
│       └── openai.yaml
└── cognitive-rhythm-writing/
    ├── SKILL.md
    └── agents/
        └── openai.yaml
```

現在の規範は各 `SKILL.md` に収まる規模であるため、`references/` には分割しない。

## スキル本文の整備

既存の規範と意図を保ち、変更範囲をAgent Skills準拠に必要な箇所へ限定する。

フロントマターは `name` と `description` のみにし、`description` は `Use when` から始まる具体的な発火条件として書く。

`cognitive-rhythm-writing` から別スキルを相対パスで直接参照している箇所は、スキル名による必須依存の宣言へ変更する。

各スキルの `agents/openai.yaml` には、本文から導いた表示名、短い説明、スキル名を明示した既定プロンプトだけを置く。

## 出典の表示

各 `SKILL.md` の末尾とリポジトリ直下の `README.md` に、現在の規範が次のGistを原典として整備されたことを明記する。

- `japanese-tech-writing`：<https://gist.github.com/k16shikano/fd287c3133457c4fd8f5601d34aa817d>
- `cognitive-rhythm-writing`：<https://gist.github.com/k16shikano/eb2929f13ed19c97188393d297be8432>

出典表示では原典と現在版を同一視せず、現在版にはAgent Skills準拠とその後の改訂が含まれることを示す。

## 検証

各スキルは個別にRED、GREEN、REFACTORの順で検証する。

編集前には、スキルを与えない適用シナリオで基準となる失敗を確認する。

編集後には、同じ種類のシナリオへスキルを適用し、文章規範の検索、判断、適用ができることを確認する。

さらに、公式の `quick_validate.py` でフロントマター、命名、ディレクトリ構成を検査し、相対参照とメタデータの整合性を確認する。

## 公開

検証済みファイルだけをConventional Commits形式でコミットする。

GitHub CLIの認証と対象アカウントを確認してから、`otsune/japanese-writing-skills` をMIT Licenseの公開リポジトリとして作成し、`main` ブランチをpushする。

既に同名リポジトリが存在する場合は上書きせず、内容と所有者を確認してから処理を止める。

## 完了条件

二つのスキルが個別にAgent Skillsバリデーションを通る。

GitHub上の公開リポジトリから各スキルのファイルを参照できる。

READMEに記載した導入方法が公開URLとディレクトリ構成に一致する。

READMEと各 `SKILL.md` から、対応する原典Gistを確認できる。
