#!/usr/bin/env python3
"""Convert the Spamhaus DROP JSON (one object per line) to a plain list UniFi can import."""
import ipaddress, json, os, urllib.request

BASE = "https://www.spamhaus.org/drop/"
LISTS = {"drop_v4.json": "drop.txt", "drop_v6.json": "dropv6.txt"}

def convert(raw, source):
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    meta = next(r for r in rows if r.get("type") == "metadata")
    nets = [r for r in rows if "cidr" in r]
    # Refuse empty or truncated downloads, so the last good file is kept
    if not nets or len(nets) != meta["records"]:
        raise ValueError(f"{source}: got {len(nets)} of {meta['records']} records")
    for r in nets:
        ipaddress.ip_network(r["cidr"])  # raises on anything that isn't a network
    # UniFi format: one CIDR per line, no comments, headers or extra columns
    return "".join(f"{r['cidr']}\n" for r in nets)

def main():
    results = {}
    for source, target in LISTS.items():
        req = urllib.request.Request(BASE + source,
                                     headers={"User-Agent": "drop-txt-converter"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            results[target] = convert(resp.read().decode("utf-8"), source)
    for target, text in results.items():
        with open(target + ".tmp", "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(target + ".tmp", target)

if __name__ == "__main__":
    main()
