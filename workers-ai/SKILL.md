---
name: workers-ai
description: Use when you need to run inference on Cloudflare Workers AI (LLMs, embeddings, image generation, speech-to-text). Includes model recommendations, binding usage, REST API examples, and best practices.
---

# Cloudflare Workers AI

Workers AI は Cloudflare のグローバルエッジネットワーク上で動作するサーバーレス AI 推論サービスです。低遅延で世界中のリージョンから利用できます。

## 推奨モデル（2026年時点）

| カテゴリ     | モデルID                                      | 用途                     | 備考                  |
|--------------|-----------------------------------------------|--------------------------|-----------------------|
| LLM          | `@cf/meta/llama-3.1-8b-instruct`              | 汎用テキスト生成         | バランスが良い        |
| LLM          | `@cf/meta/llama-3.3-70b-instruct`             | 高性能推論               | 品質重視              |
| LLM          | `@cf/mistralai/mistral-7b-instruct-v0.2`      | 軽量・高速               | コスト重視            |
| Embedding    | `@cf/baai/bge-base-en-v1.5`                   | ベクトル埋め込み         | RAG に最適            |
| Image        | `@cf/stabilityai/stable-diffusion-xl-base-1.0`| 画像生成                 | Stable Diffusion XL   |
| Speech       | `@cf/openai/whisper`                          | 音声 → テキスト          | 音声認識              |

## Workers での呼び出し方

### Binding（推奨）

```ts
// wrangler.toml
[ai]
binding = "AI"

// src/index.ts
const res = await env.AI.run("@cf/meta/llama-3.1-8b-instruct", {
  messages: [
    { role: "system", content: "You are a helpful assistant." },
    { role: "user", content: "Explain Workers AI" }
  ]
});
```

### REST API

```bash
curl -X POST \
  https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run \
  -H "Authorization: Bearer {api_token}" \
  -d '{"messages":[{"role":"user","content":"Hello"}]}'
```

## Hermes での利用

- テキスト生成 → `llama-3.1-8b` または `llama-3.3-70b`
- RAG → `bge-base-en-v1.5` で埋め込み取得後 Vectorize と組み合わせ
- 画像生成 → Stable Diffusion モデル

## 注意点
- 無料枠あり（超過時は従量課金）
- モデルごとにコンテキスト長・レート制限が異なる
- 本番運用時は **AI Gateway** と併用を推奨

## 関連スキル
- `wrangler`
- `vectorize`
- `agents-sdk`
