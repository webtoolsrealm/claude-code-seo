#!/usr/bin/env python3
"""
PostToolUse hook: after Claude writes or edits an HTML file, check its on-page SEO
basics and report problems back to Claude so it can fix them.

Part of Claude Code SEO by Web Tools Realm (https://webtoolsrealm.com).
Uses only the Python standard library.
"""

import json
import os
import sys
from html.parser import HTMLParser

HTML_EXT = (".html", ".htm")
# Partial templates rarely contain a full <head>, so skip them.
SKIP_HINTS = ("partial", "component", "_", "include", "fragment")


class SEOParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.has_html = self.has_head = False
        self.description = None
        self.canonical = False
        self.viewport = False
        self.lang = None
        self.robots = ""
        self.h1 = 0
        self.imgs_no_alt = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.has_html = True
            self.lang = a.get("lang")
        elif tag == "head":
            self.has_head = True
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.description = a.get("content", "").strip()
            elif name == "viewport":
                self.viewport = True
            elif name == "robots":
                self.robots = a.get("content", "").lower()
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img" and "alt" not in a:
            self.imgs_no_alt += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def lint(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        p = SEOParser()
        p.feed(f.read())
    if not (p.has_html or p.has_head):
        return []  # a fragment, not a full page

    issues = []
    t = p.title.strip()
    if not t:
        issues.append("Missing <title>")
    elif len(t) > 60:
        issues.append(f"Title is {len(t)} chars (aim for 30-60)")
    elif len(t) < 30:
        issues.append(f"Title is only {len(t)} chars (aim for 30-60)")
    if p.description is None or not p.description:
        issues.append('Missing <meta name="description">')
    elif len(p.description) > 160:
        issues.append(f"Meta description is {len(p.description)} chars (aim for 70-160)")
    elif len(p.description) < 70:
        issues.append(f"Meta description is only {len(p.description)} chars (aim for 70-160)")
    if p.h1 == 0:
        issues.append("No <h1> on the page")
    elif p.h1 > 1:
        issues.append(f"{p.h1} <h1> tags (use exactly one)")
    if not p.canonical:
        issues.append('Missing <link rel="canonical">')
    if not p.viewport:
        issues.append('Missing <meta name="viewport"> (not mobile-friendly)')
    if not p.lang:
        issues.append("Missing lang attribute on <html>")
    if "noindex" in p.robots:
        issues.append("Page has noindex: confirm this is intentional")
    if p.imgs_no_alt:
        issues.append(f"{p.imgs_no_alt} <img> tag(s) without alt text")
    return issues


def main():
    if os.environ.get("SEO_LINT_DISABLE") == "1":
        return 0
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    path = (data.get("tool_input") or {}).get("file_path", "")
    if not path.lower().endswith(HTML_EXT) or not os.path.isfile(path):
        return 0
    if any(h in os.path.basename(path).lower() for h in SKIP_HINTS):
        return 0
    issues = lint(path)
    if not issues:
        return 0
    msg = [f"SEO check for {os.path.basename(path)} found {len(issues)} issue(s):"]
    msg += [f"  - {i}" for i in issues]
    msg.append("Fix these if the page is meant to be indexed. "
               "(Set SEO_LINT_DISABLE=1 to turn this check off.)")
    print("\n".join(msg), file=sys.stderr)
    return 2  # exit code 2 sends stderr back to Claude


if __name__ == "__main__":
    sys.exit(main())
