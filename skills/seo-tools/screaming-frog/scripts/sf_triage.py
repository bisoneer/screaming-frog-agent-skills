#!/usr/bin/env python3
"""Triage a Screaming Frog "Internal:All" CSV export into findings. Stdlib only.

Usage:
  python3 sf_triage.py --csv seo/crawls/sf/<run>/internal_all.csv [--priority urls-priority.txt] \
      [--max-depth 3] [--max-inlinks 1] > seo/crawls/sf-triage.json
Counts HTML URLs only (rows whose content type contains "html"; all rows when there is no
content type column). Column names follow the Internal tab in the SEO Spider user guide;
missing columns are listed in "missing_columns" and their checks are skipped, never guessed.
Thresholds are triage cut-offs for review, not ranking rules.
"""
import argparse
import collections
import csv
import json
import re

COLUMNS = {
    "url": ["address"],
    "content": ["content type", "content"],
    "status": ["status code"],
    "indexability": ["indexability"],
    "indexability_status": ["indexability status"],
    "title": ["title 1"],
    "meta_description": ["meta description 1"],
    "h1": ["h1-1"],
    "canonical": ["canonical link element 1", "canonical link element"],
    "depth": ["crawl depth"],
    "unique_inlinks": ["unique inlinks"],
}


def norm(name):
    name = name.strip().lower().replace("\u2013", "-").replace("\u2014", "-")
    name = re.sub(r"\s*-\s*", "-", name)
    return re.sub(r"\s+", " ", name)


def column_map(header):
    by_norm = {norm(h): h for h in header}
    cols = {}
    for key, candidates in COLUMNS.items():
        for c in candidates:
            if c in by_norm:
                cols[key] = by_norm[c]
                break
    return cols


def to_int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def triage(path, priority=None, max_depth=3, max_inlinks=1):
    priority = priority or set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        cols = column_map(reader.fieldnames or [])
        rows = list(reader)

    def get(row, key):
        return (row.get(cols[key]) or "").strip() if key in cols else ""

    if "content" in cols:
        rows = [r for r in rows if "html" in get(r, "content").lower()]
    status_counts, reasons, titles = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    out = {"csv": str(path), "html_urls": len(rows), "missing_columns": sorted(k for k in COLUMNS if k not in cols),
           "non_200": [], "missing": {"title": [], "meta_description": [], "h1": []}, "deep_pages": [],
           "weakly_linked": []}
    hits = collections.defaultdict(list)
    for r in rows:
        url, code = get(r, "url"), get(r, "status")
        status_counts[code] += 1
        if code and code != "200":
            out["non_200"].append({"url": url, "status_code": code})
            hits[url].append("non_200")
        if "indexability" in cols and get(r, "indexability").lower() != "indexable":
            reasons[get(r, "indexability_status") or "unknown"] += 1
            continue
        if code != "200":
            continue
        for field in ("title", "meta_description", "h1"):
            if field in cols and not get(r, field):
                out["missing"][field].append(url)
                hits[url].append("missing_" + field)
        if get(r, "title"):
            titles[get(r, "title")].append(url)
        depth = to_int(get(r, "depth"))
        if depth is not None and depth > max_depth:
            out["deep_pages"].append({"url": url, "crawl_depth": depth})
            hits[url].append("deep_page")
        inlinks = to_int(get(r, "unique_inlinks"))
        if inlinks is not None and inlinks <= max_inlinks and depth != 0:
            out["weakly_linked"].append({"url": url, "unique_inlinks": inlinks})
            hits[url].append("weakly_linked")
    out["status_counts"] = dict(sorted(status_counts.items()))
    out["non_indexable_reasons"] = dict(sorted(reasons.items()))
    out["duplicate_titles"] = {k: v for k, v in sorted(titles.items()) if len(v) > 1}
    out["priority_hits"] = {u: hits[u] for u in sorted(priority) if hits.get(u)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", required=True)
    ap.add_argument("--priority")
    ap.add_argument("--max-depth", type=int, default=3)
    ap.add_argument("--max-inlinks", type=int, default=1)
    a = ap.parse_args()
    priority = set()
    if a.priority:
        with open(a.priority, encoding="utf-8") as f:
            priority = {ln.strip() for ln in f if ln.strip() and not ln.startswith("#")}
    print(json.dumps(triage(a.csv, priority, a.max_depth, a.max_inlinks), indent=2))


if __name__ == "__main__":
    main()
