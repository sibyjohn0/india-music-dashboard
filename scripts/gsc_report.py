#!/usr/bin/env python3
"""Search Console report: site totals, top pages and queries, and index status
for chosen URLs. Reuses the read-only token from fetch_gsc_coverage.py
(~/.google-mcp/tokens/gsc_read.json); signs in through the browser if it has
expired. Run: python3 scripts/gsc_report.py [days] [url ...]
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_gsc_coverage import SITE, creds  # noqa: E402
from googleapiclient.discovery import build  # noqa: E402

OUT = Path.home() / ".google-mcp" / "gsc_report.json"  # kept out of the public repo


def main():
    args = sys.argv[1:]
    days = int(args.pop(0)) if args and args[0].isdigit() else 28
    inspect = args or ["https://indiemusicindia.com/indian-indie-music-2026/"]
    svc = build("searchconsole", "v1", credentials=creds(), cache_discovery=False)
    end = datetime.date.today() - datetime.timedelta(days=2)  # GSC lags ~2 days
    start = end - datetime.timedelta(days=days - 1)
    mid = start + datetime.timedelta(days=days // 2)

    def q(dims, s=start, e=end, limit=250):
        body = {"startDate": s.isoformat(), "endDate": e.isoformat(), "dimensions": dims, "rowLimit": limit}
        return svc.searchanalytics().query(siteUrl=SITE, body=body).execute().get("rows", [])

    def total(s, e):
        r = q([], s, e)
        return r[0] if r else {}

    out = {"range": [start.isoformat(), end.isoformat()],
           "first_half": total(start, mid), "second_half": total(mid + datetime.timedelta(days=1), end),
           "pages": q(["page"]), "queries": q(["query", "page"], limit=1000), "inspect": {}}
    for u in inspect:
        r = svc.urlInspection().index().inspect(body={"inspectionUrl": u, "siteUrl": SITE}).execute()
        st = r.get("inspectionResult", {}).get("indexStatusResult", {})
        out["inspect"][u] = {k: st.get(k) for k in ("verdict", "coverageState", "lastCrawlTime", "googleCanonical", "indexingState")}
    OUT.write_text(json.dumps(out, indent=1))

    page1 = [r for r in out["queries"] if r["position"] <= 10]
    print(f"{start} to {end}: {sum(r['clicks'] for r in out['pages'])} clicks, "
          f"{sum(r['impressions'] for r in out['pages'])} impressions, {len(out['pages'])} pages with impressions, "
          f"{len(page1)} query-page pairs on page one")
    for u, v in out["inspect"].items():
        print(u, v)
    print("saved", OUT)


if __name__ == "__main__":
    main()
