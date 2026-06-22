---
name: cloudflare-tunnel
description: Use when setting up, managing, or troubleshooting Cloudflare Tunnel (cloudflared). Covers tunnel creation, routing, service configuration, Docker usage, and secure exposure of local services.
---

# Cloudflare Tunnel

Cloudflare Tunnel（`cloudflared`）は、ローカルサーバーをインターネットに安全に公開するためのトンネルサービスです。ポート開放不要で、Cloudflare のエッジ経由でアクセスできます。

## 主な用途
- ローカル Web サービス（Hermes ダッシュボード、n8n、Home Assistant など）の公開
- ポート開放せずに HTTPS で公開
- Cloudflare Access / Zero Trust と組み合わせた認証

## 基本コマンド

| コマンド | 用途 |
|----------|------|
| `cloudflared tunnel login` | Cloudflare アカウントで認証 |
| `cloudflared tunnel create <name>` | 新しいトンネルを作成 |
| `cloudflared tunnel route dns <tunnel> <domain>` | DNS レコードを作成 |
| `cloudflared tunnel run <tunnel>` | トンネルを実行 |
| `cloudflared tunnel list` | トンネル一覧表示 |
| `cloudflared tunnel delete <tunnel>` | トンネル削除 |

## 典型的なセットアップ手順

```bash
# 1. ログイン
cloudflared tunnel login

# 2. トンネル作成
cloudflared tunnel create hermes-tunnel

# 3. DNS ルーティング
cloudflared tunnel route dns hermes-tunnel hermes.example.com

# 4. config.yml 作成
cloudflared tunnel run hermes-tunnel
```

### config.yml の例

```yaml
tunnel: <tunnel-uuid>
credentials-file: /home/user/.cloudflared/<tunnel-uuid>.json

ingress:
  - hostname: hermes.example.com
    service: http://localhost:9119
  - service: http_status:404
```

## サービスとして常時起動

### systemd（Linux）

```bash
sudo cloudflared service install
sudo systemctl enable --now cloudflared
```

### Docker

```bash
docker run -d \
  --name cloudflared \
  -v $HOME/.cloudflared:/home/nonroot/.cloudflared \
  cloudflare/cloudflared:latest tunnel run <tunnel>
```

## Hermes との組み合わせ例

- Hermes ダッシュボード（9119番ポート）を Cloudflare Tunnel で公開
- Tailscale と併用して内部アクセスと外部アクセスの両立
- Cloudflare Access でメール認証を追加

## 注意点・ベストプラクティス
- トンネル UUID と credentials ファイルは厳重管理
- `cloudflared` は定期的に更新する
- 本番環境では `cloudflared` を systemd または Docker で常時起動推奨
- 複数のサービスを1つのトンネルで公開可能（ingress ルールで制御）

## 関連スキル
- `wrangler`
- `workers-ai`
```