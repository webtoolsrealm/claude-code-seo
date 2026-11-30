#!/usr/bin/env python3
"""
SEO Meta Tag Auditor (part of Claude Code SEO by Web Tools Realm, https://webtoolsrealm.com)
Bulk-check pages for missing or badly sized titles, meta descriptions,
H1s, canonicals, noindex flags and duplicates. Outputs CSV and HTML reports.

Usage:
  python meta_auditor.py https://example.com https://example.com/about
  python meta_auditor.py --file urls.txt
  python meta_auditor.py --sitemap https://example.com/sitemap.xml
"""

import argparse
import csv
import html
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import urljoin, urldefrag

import requests
from bs4 import BeautifulSoup

# Windows consoles default to a legacy code page; force UTF-8 so symbols print.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

__version__ = "1.0.0"

USER_AGENT = f"SEO-Meta-Auditor/{__version__} (+https://webtoolsrealm.com)"

TITLE_MIN, TITLE_MAX = 30, 60
DESC_MIN, DESC_MAX = 70, 160


def normalize(url):
    url, _ = urldefrag(url.strip())
    return url.rstrip("/") if url.count("/") > 3 else url


def fetch_sitemap(url, timeout, seen=None):
    """Return all page URLs from a sitemap or sitemap index (recursive)."""
    seen = seen or set()
    if url in seen:
        return []
    seen.add(url)
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.content, "xml")
    urls = []
    if soup.find("sitemapindex"):
        for loc in soup.select("sitemap > loc"):
            urls.extend(fetch_sitemap(loc.get_text(strip=True), timeout, seen))
    else:
        urls = [loc.get_text(strip=True) for loc in soup.select("url > loc")]
    return urls


def audit_url(url, timeout):
    row = {"url": url, "status": "", "final_url": "", "title": "", "title_len": 0,
           "description": "", "desc_len": 0, "h1_count": 0, "h1": "",
           "canonical": "", "robots": "", "lang": "", "viewport": "", "issues": []}
    issues = row["issues"]
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT},
                            timeout=timeout, allow_redirects=True)
    except requests.RequestException as e:
        row["status"] = "ERROR"
        issues.append(f"Fetch failed: {e.__class__.__name__}")
        return row

    row["status"] = resp.status_code
    row["final_url"] = resp.url
    if resp.history:
        issues.append(f"Redirects ({len(resp.history)} hop) to {resp.url}")
    if resp.status_code >= 400:
        issues.append(f"HTTP {resp.status_code}")
        return row
    if "html" not in resp.headers.get("Content-Type", "html"):
        issues.append("Not an HTML page")
        return row

    soup = BeautifulSoup(resp.text, "html.parser")

    # Title
    t = soup.title.get_text(" ", strip=True) if soup.title else ""
    row["title"], row["title_len"] = t, len(t)
    if not t:
        issues.append("Missing title")
    elif len(t) < TITLE_MIN:
        issues.append(f"Title too short ({len(t)} chars)")
    elif len(t) > TITLE_MAX:
        issues.append(f"Title too long ({len(t)} chars)")

    # Meta description
    d_tag = soup.find("meta", attrs={"name": lambda v: v and v.lower() == "description"})
    d = (d_tag.get("content") or "").strip() if d_tag else ""
    row["description"], row["desc_len"] = d, len(d)
    if not d:
        issues.append("Missing meta description")
    elif len(d) < DESC_MIN:
        issues.append(f"Description too short ({len(d)} chars)")
    elif len(d) > DESC_MAX:
        issues.append(f"Description too long ({len(d)} chars)")

    # H1
    h1s = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
    row["h1_count"] = len(h1s)
    row["h1"] = h1s[0] if h1s else ""
    if not h1s:
        issues.append("Missing H1")
    elif len(h1s) > 1:
        issues.append(f"Multiple H1s ({len(h1s)})")
    elif h1s[0] and h1s[0] == t:
        issues.append("H1 identical to title")

    # Canonical
    c_tag = soup.find("link", rel=lambda v: v and "canonical" in [x.lower() for x in (v if isinstance(v, list) else [v])])
    canonical = urljoin(resp.url, c_tag.get("href", "")) if c_tag else ""
    row["canonical"] = canonical
    if not canonical:
        issues.append("Missing canonical")
    elif normalize(canonical) != normalize(resp.url):
        issues.append("Canonical points to another URL")

    # Robots (meta + header)
    r_tag = soup.find("meta", attrs={"name": lambda v: v and v.lower() in ("robots", "googlebot")})
    robots = ", ".join(filter(None, [
        (r_tag.get("content") or "").strip() if r_tag else "",
        resp.headers.get("X-Robots-Tag", ""),
    ]))
    row["robots"] = robots
    if "noindex" in robots.lower():
        issues.append("Page is noindex")

    # Lang + viewport
    html_tag = soup.find("html")
    row["lang"] = html_tag.get("lang", "") if html_tag else ""
    if not row["lang"]:
        issues.append("Missing html lang")
    vp = soup.find("meta", attrs={"name": "viewport"})
    row["viewport"] = vp.get("content", "") if vp else ""
    if not vp:
        issues.append("Missing viewport (not mobile-friendly)")

    return row


def flag_duplicates(rows):
    for field, label in (("title", "Duplicate title"), ("description", "Duplicate description")):
        counts = Counter(r[field] for r in rows if r[field])
        for r in rows:
            if r[field] and counts[r[field]] > 1:
                r["issues"].append(f"{label} ({counts[r[field]]} pages)")


def write_csv(rows, path):
    fields = ["url", "status", "final_url", "title", "title_len", "description",
              "desc_len", "h1_count", "h1", "canonical", "robots", "lang",
              "viewport", "issue_count", "issues"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({**{k: r[k] for k in fields if k in r},
                        "issue_count": len(r["issues"]),
                        "issues": " | ".join(r["issues"])})


def write_html(rows, path):
    total = len(rows)
    clean = sum(1 for r in rows if not r["issues"])
    issue_counts = Counter(i.split(" (")[0] for r in rows for i in r["issues"])
    e = html.escape

    summary = "".join(f"<tr><td>{e(k)}</td><td>{v}</td></tr>"
                      for k, v in issue_counts.most_common())
    body = ""
    for r in sorted(rows, key=lambda r: -len(r["issues"])):
        badge = "ok" if not r["issues"] else "bad"
        issues = "<br>".join(e(i) for i in r["issues"]) or "No issues"
        body += (f"<tr><td><a href='{e(r['url'])}' target='_blank'>{e(r['url'])}</a></td>"
                 f"<td>{e(str(r['status']))}</td>"
                 f"<td>{e(r['title'])}<small>{r['title_len']} chars</small></td>"
                 f"<td>{e(r['description'])}<small>{r['desc_len']} chars</small></td>"
                 f"<td class='{badge}'>{issues}</td></tr>")

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SEO Meta Audit Report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:24px;color:#1a1a1a}}
h1{{margin:0 0 4px}} .muted{{color:#666}}
.cards{{display:flex;gap:12px;margin:16px 0;flex-wrap:wrap}}
.card{{border:1px solid #ddd;border-radius:8px;padding:12px 16px;min-width:140px}}
.card b{{display:block;font-size:26px}}
table{{border-collapse:collapse;width:100%;margin-top:12px;font-size:14px}}
th,td{{border-bottom:1px solid #eee;padding:8px;text-align:left;vertical-align:top}}
th{{background:#f6f6f6}} small{{display:block;color:#888}}
td.bad{{color:#b00020}} td.ok{{color:#0a7a2f}}
</style></head><body>
<h1>SEO Meta Audit Report</h1>
<div class="muted">Generated {datetime.now():%Y-%m-%d %H:%M} by SEO Meta Auditor v{__version__}</div>
<div class="cards">
<div class="card"><b>{total}</b>Pages checked</div>
<div class="card"><b>{clean}</b>Pages with no issues</div>
<div class="card"><b>{sum(issue_counts.values())}</b>Total issues</div>
</div>
<h2>Issues by type</h2><table><tr><th>Issue</th><th>Pages</th></tr>{summary}</table>
<h2>Pages</h2><table><tr><th>URL</th><th>Status</th><th>Title</th><th>Description</th><th>Issues</th></tr>{body}</table>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def main():
    p = argparse.ArgumentParser(description="Bulk SEO meta tag auditor")
    p.add_argument("urls", nargs="*", help="URLs to audit")
    p.add_argument("-f", "--file", help="Text file with one URL per line")
    p.add_argument("-s", "--sitemap", help="Sitemap or sitemap index URL")
    p.add_argument("-o", "--output", default="meta_audit", help="Output file name without extension")
    p.add_argument("-w", "--workers", type=int, default=5, help="Parallel requests (default 5)")
    p.add_argument("-t", "--timeout", type=int, default=15, help="Request timeout in seconds")
    p.add_argument("--limit", type=int, default=0, help="Max URLs to check (0 = no limit)")
    p.add_argument("--version", action="version", version=__version__)
    a = p.parse_args()

    urls = list(a.urls)
    if a.file:
        with open(a.file, encoding="utf-8") as f:
            urls += [l.strip() for l in f if l.strip() and not l.startswith("#")]
    if a.sitemap:
        try:
            urls += fetch_sitemap(a.sitemap, a.timeout)
        except Exception as e:
            sys.exit(f"Could not read sitemap: {e}")
    urls = list(dict.fromkeys(urls))
    if a.limit:
        urls = urls[:a.limit]
    if not urls:
        p.print_help()
        sys.exit(1)

    print(f"Auditing {len(urls)} URL(s) with {a.workers} workers...\n")
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        rows = list(ex.map(lambda u: audit_url(u, a.timeout), urls))
    flag_duplicates(rows)

    for r in rows:
        mark = "OK " if not r["issues"] else f"{len(r['issues']):>2} "
        print(f"[{mark}] {r['url']}")
        for i in r["issues"]:
            print(f"       - {i}")

    write_csv(rows, a.output + ".csv")
    write_html(rows, a.output + ".html")
    clean = sum(1 for r in rows if not r["issues"])
    print(f"\n{clean}/{len(rows)} pages clean. Reports saved: {a.output}.csv, {a.output}.html")
    print("\nCheck redirects, status codes and SSL for these pages online, free:")
    print("  https://webtoolsrealm.com/tool/redirect-checker")
    print("  https://webtoolsrealm.com/tool/http-status-code-checker")
    print("  https://webtoolsrealm.com/tool/ssl-checker")


if __name__ == "__main__":
    main()
