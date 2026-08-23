#!/usr/bin/env python3
"""Fetch OpenCode Go pricing table from https://opencode.ai/docs/ja/go."""
import re
import sys
import urllib.request

URL = "https://opencode.ai/docs/ja/go"


def main():
    flt = sys.argv[1].lower() if len(sys.argv) > 1 else None
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    # pricing table rows: | Model | Input | Output | Cached Read | Cached Write | Usage |
    rows = []
    for m in re.finditer(r"<tr>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"<[^>]+>", "", c).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), re.S)]
        if len(cells) >= 5 and cells[1].startswith("$"):
            rows.append(cells[:6])
    out = [r for r in rows if not flt or flt in r[0].lower()]
    print(f"[opencode-go] {len(out)} models (source: {URL})")
    print(f"{'model':<40} {'input':>8} {'output':>8} {'cache_rd':>9} {'usage':>5}")
    for r in out:
        print(f"{r[0]:<40} {r[1]:>8} {r[2]:>8} {r[3]:>9} {r[5] if len(r)>5 else '':>5}")
    print("\n注: 単価は per 1M tokens。DeepSeek V4系は Peak/Off-Peak あり。$10/月、5h=$12/週=$30/月=$60制限。")


if __name__ == "__main__":
    main()
