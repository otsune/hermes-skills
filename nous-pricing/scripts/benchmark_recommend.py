#!/usr/bin/env python3
"""Recommend coding models: Aider polyglot benchmark score + price.

Fetches the official leaderboard YAML, joins with live pricing from the
same source as `hermes setup`, and ranks by cost-efficiency.

Usage: benchmark_recommend.py [budget_per_task_usd] [filter]
  budget: max acceptable cost per polyglot run (default: no limit)
"""
import os
import re
import sys
import urllib.request

# --- portable Hermes install/venv resolution (Windows + POSIX) ---
def _find_hermes_root():
    if os.environ.get("HERMES_AGENT_DIR"):
        return os.environ["HERMES_AGENT_DIR"]
    home = os.path.expanduser("~")
    loc = os.environ.get("LOCALAPPDATA", os.path.join(home, "AppData", "Local"))
    for c in (os.path.join(loc, "hermes", "hermes-agent"),
              os.path.join(home, "hermes-agent"),
              "/home/otsune/hermes-agent"):
        if os.path.isdir(c):
            return c
    return None

def _venv_python(root):
    for p in (os.path.join(root, "venv", "Scripts", "python.exe"),
              os.path.join(root, "venv", "bin", "python")):
        if os.path.exists(p):
            return p
    return None

_ROOT = _find_hermes_root()
_VENV = _venv_python(_ROOT) if _ROOT else None
if _VENV and sys.executable != _VENV:
    os.execv(_VENV, [_VENV, __file__] + sys.argv[1:])

import yaml

LEADERBOARD = ("https://raw.githubusercontent.com/Aider-AI/aider/main/"
               "aider/website/_data/polyglot_leaderboard.yml")

# model-name fragments in aider leaderboard -> regex to match pricing keys
ALIASES = [
    (r"claude-sonnet-4\.?5", "anthropic/claude-sonnet-4.5"),
    (r"claude-sonnet-4\.?6", "anthropic/claude-sonnet-4.6"),
    (r"deepseek-v4-flash", "deepseek/deepseek-v4-flash-latest"),
    (r"deepseek-v4-pro", "deepseek/deepseek-v4-pro"),
    (r"glm-5p2|glm-5\.2", "*glm-5p2*"),
    (r"kimi-k2p6|kimi-k2\.6", "*kimi-k2p6*"),
    (r"gpt-oss-120b", "*gpt-oss-120b*"),
    (r"qwen3\.7-plus|qwen3p7-plus", "*qwen3p7-plus*"),
    (r"minimax-m3|minimax-m3", "*minimax-m3*"),
]


def load_yaml():
    req = urllib.request.Request(LEADERBOARD, headers={"User-Agent": "Mozilla/5.0"})
    return yaml.safe_load(urllib.request.urlopen(req, timeout=30))


def main():
    budget = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else None
    flt = sys.argv[2].lower() if budget is not None and len(sys.argv) > 2 else (
        sys.argv[1].lower() if len(sys.argv) > 1 else None)
    sys.path.insert(0, "/home/otsune/hermes-agent")
    from hermes_cli.models import get_pricing_for_provider

    pricing = {}
    for prov in ("nous", "openrouter"):
        try:
            pricing.update(get_pricing_for_provider(prov))
        except Exception:
            pass

    rows = []
    for e in load_yaml():
        name = e.get("model", "")
        if flt and flt not in name.lower():
            continue
        cost = e.get("total_cost") or 0
        pct = e.get("pass_rate_2") or 0
        if pct < 30:   # skip junk entries
            continue
        # find live per-token price via alias match on normalized name
        norm = name.lower().replace(" ", "-").replace("(", "").replace(")", "")
        p_in = None
        key = f"{norm}"
        for pat, target in ALIASES:
            if re.search(pat, norm):
                cands = [k for k in pricing if k.replace("p", ".").find(target.strip("*").replace("p",".")) >= 0] \
                    if target.startswith("*") else [target]
                for c in cands:
                    if c in pricing:
                        p_in = float(pricing[c]["prompt"]) * 1e6
                        break
            if p_in:
                break
        eff = pct / cost if cost > 0 else float(pct) * 1000  # % per $ (proxy)
        rows.append((eff, name, pct, cost, p_in))

    rows.sort(reverse=True)
    print(f"{'model':<50} {'score%':>7} {'$/run':>8} {'live $in/1M':>12} {'%/USD':>8}")
    for eff, name, pct, cost, p_in in rows[:20]:
        if budget is not None and cost > budget * 225 / 10:  # rough per-task cap
            continue
        pin = f"${p_in:.2f}" if p_in else "-"
        print(f"{name:<50} {pct:>7.1f} {cost:>8.2f} {pin:>12} {eff:>8.1f}")
    print("\n%/USD = pass_rate_2 ÷ ベンチ実行コスト。高いほど費用対効果大。")


if __name__ == "__main__":
    main()
