#!/usr/bin/env python3
"""Print model pricing table (same source as `hermes setup`).

Usage: nous_pricing.py [provider] [filter]
  provider: nous (default), openrouter, ai-gateway, deepinfra, fireworks, novita
  filter:   substring match on model id
"""
import os
import sys

if sys.executable != "/home/otsune/hermes-agent/.venv/bin/python":
    venv = "/home/otsune/hermes-agent/.venv/bin/python"
    os.execv(venv, [venv, __file__] + sys.argv[1:])

sys.path.insert(0, "/home/otsune/hermes-agent")
from hermes_cli.models import get_pricing_for_provider


def fmt(per_tok):
    # per-token -> per 1M tokens USD
    try:
        v = float(per_tok) * 1_000_000
        return f"${v:.2f}" if v >= 0.01 else f"${v:.4f}"
    except (TypeError, ValueError):
        return "?"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    provider = "nous"
    if args and args[0].lower() in ("nous", "openrouter", "ai-gateway", "deepinfra", "fireworks", "novita"):
        provider = args.pop(0).lower()
    flt = args[0].lower() if args else None
    p = get_pricing_for_provider(provider)
    rows = []
    for mid, c in sorted(p.items()):
        if flt and flt not in mid.lower():
            continue
        inp = fmt(c.get("prompt"))
        out = fmt(c.get("completion"))
        orig = c.get("original")
        note = ""
        if orig:
            o_in = float(orig.get("prompt", 0)) * 1e6
            n_in = float(c.get("prompt", 0)) * 1e6
            if o_in > n_in:
                note = " (sale)"
        rows.append((mid, inp + note, out))
    print(f"[{provider}] {len(rows)} models")
    print(f"{'model':<55} {'input/1M':>14} {'output/1M':>12}")
    for m, i, o in rows:
        print(f"{m:<55} {i:>14} {o:>12}")


if __name__ == "__main__":
    main()
