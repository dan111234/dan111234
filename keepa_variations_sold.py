#!/usr/bin/env python3
"""
Keepa API: 한 리스팅의 모든 variation 중 "50+ bought in past month" 제품 찾기.

사용법:
    export KEEPA_API_KEY=your_key
    python3 keepa_variations_sold.py B0XXXXXXXX [--domain 1] [--min 50]

- 아무 ASIN(부모/자식 상관없음)을 넣으면 부모 리스팅의 전체 variation을 찾아
  각 variation의 monthlySold(= Amazon "X+ bought in past month")를 조회합니다.
- domain: 1=US(.com), 2=UK, 3=DE, 4=FR, 5=JP, 6=CA, 8=IT, 9=ES, 10=IN, 11=MX
- 토큰: ASIN 1개당 약 1 토큰.
"""
import argparse
import csv
import gzip
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.keepa.com/product"


def fetch(key, domain, asins):
    params = {"key": key, "domain": domain, "asin": ",".join(asins)}
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                raw = r.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                data = json.loads(raw.decode())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if e.code == 429:  # 토큰 부족 -> 대기 후 재시도
                wait = 60
                try:
                    wait = max(5, json.loads(body).get("refillIn", 60000) / 1000)
                except Exception:
                    pass
                print(f"[토큰 부족] {wait:.0f}초 대기...", file=sys.stderr)
                time.sleep(wait)
                continue
            sys.exit(f"HTTP {e.code}: {body}")
        print(f"[tokensLeft={data.get('tokensLeft')}]", file=sys.stderr)
        return data.get("products") or []
    sys.exit("재시도 횟수 초과")


def attrs_str(v):
    return ", ".join(f"{a.get('dimension')}: {a.get('value')}" for a in (v.get("attributes") or []))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("asin")
    p.add_argument("--domain", type=int, default=1)
    p.add_argument("--min", type=int, default=50, help="기준 판매량 (기본 50)")
    p.add_argument("--csv", help="결과 CSV 저장 경로")
    a = p.parse_args()

    key = os.environ.get("KEEPA_API_KEY")
    if not key:
        sys.exit("KEEPA_API_KEY 환경변수를 설정하세요.")

    first = fetch(key, a.domain, [a.asin])
    if not first:
        sys.exit("상품을 찾지 못했습니다.")
    prod = first[0]
    parent = prod.get("parentAsin") or prod.get("asin")
    variations = prod.get("variations")

    if not variations and parent != prod.get("asin"):
        pp = fetch(key, a.domain, [parent])
        variations = pp[0].get("variations") if pp else None

    if not variations:
        print("variation 정보가 없습니다. 단일 상품으로 처리합니다.")
        variations = [{"asin": prod["asin"], "attributes": []}]

    attr_map = {v["asin"]: attrs_str(v) for v in variations}
    child_asins = list(attr_map)
    print(f"부모 ASIN: {parent} / variation {len(child_asins)}개 조회 중...\n", file=sys.stderr)

    rows = []
    for i in range(0, len(child_asins), 100):
        for c in fetch(key, a.domain, child_asins[i:i + 100]):
            ms = c.get("monthlySold")  # 없으면 Amazon에 배지 없음
            rows.append({
                "asin": c.get("asin"),
                "monthlySold": ms if ms is not None else 0,
                "variation": attr_map.get(c.get("asin"), ""),
                "title": (c.get("title") or "")[:80],
            })

    rows.sort(key=lambda r: r["monthlySold"], reverse=True)
    hits = [r for r in rows if r["monthlySold"] >= a.min]

    print(f"=== {a.min}+ bought in past month: {len(hits)}개 / 전체 {len(rows)}개 ===")
    for r in hits:
        print(f"{r['asin']}  {r['monthlySold']:>6}+  | {r['variation']}")
    print("\n=== 전체 ===")
    for r in rows:
        mark = "✅" if r["monthlySold"] >= a.min else "  "
        ms = f"{r['monthlySold']}+" if r["monthlySold"] else "-"
        print(f"{mark} {r['asin']}  {ms:>7}  | {r['variation']}")

    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["asin", "monthlySold", "variation", "title"])
            w.writeheader()
            w.writerows(rows)
        print(f"\nCSV 저장: {a.csv}")


if __name__ == "__main__":
    main()
