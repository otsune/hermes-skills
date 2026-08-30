---
name: nous-pricing
description: Use when asked for LLM model pricing/costs (the table shown in `hermes setup`). Supports nous, openrouter, ai-gateway, deepinfra, fireworks, novita via one script.
---

# モデル料金表（6プロバイダ対応）

`hermes setup` のモデル選択画面と同じソース（`get_pricing_for_provider()`）からライブ料金を取得して表示する。

スクリプトは Hermes install の venv python を自動検出して実行する（`HERMES_AGENT_DIR` で明示指定も可、Windows `$LOCALAPPDATA/hermes/hermes-agent` / POSIX `~/hermes-agent` を探索）。このスキルは repos の `<repo>/nous-pricing` を profile skills（例 `$LOCALAPPDATA/hermes/skills/mlops/nous-pricing`）へコピーして使う。

```bash
python3 <skill_dir>/scripts/nous_pricing.py                    # nous（デフォルト）
python3 <skill_dir>/scripts/nous_pricing.py openrouter claude  # provider + フィルタ
```

- `<skill_dir>` = コピー先スキルディレクトリ
- provider: `nous` `openrouter` `ai-gateway` `deepinfra` `fireworks` `novita`（第1引数、省略時 nous）
- **OpenCode Go**: 別スクリプト（docs ページをスクレイプ）:
  `python3 <skill_dir>/scripts/opengo_pricing.py [filter]`
  → https://opencode.ai/docs/ja/go の単価表。per 1M tokens、Peak/Off-Peak 込み。
- **ベンチマーク推奨**: `python3 <skill_dir>/scripts/benchmark_recommend.py [budget] [filter]`
  → Aider polyglot leaderboard（GitHub YAML・公式）× ライブ単価を結合し、`%/USD`（スコア÷実行コスト）順に表示。
  budget = 1タスクあたりの許容コスト目安(USD)、filter = モデル名部分一致。
- 第2引数はモデルID部分一致フィルタ。
- 出力: model / input・output per 1M tokens (USD)。`(sale)` = 割引中（nousのみ）。
- openrouter・novita は API キー必要。

