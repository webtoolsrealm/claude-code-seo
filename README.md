<div align="center">

# 🔍 Claude Code SEO

**An SEO toolkit for Claude Code: audits, site health, redirects, schema, content briefs and AdSense readiness, as slash commands and agents.**

[![Free Online Tools](https://img.shields.io/badge/Free_SEO_%26_web_tools-webtoolsrealm.com-2ea44f?style=for-the-badge)](https://webtoolsrealm.com)
[![Claude Code Plugin](https://img.shields.io/badge/Claude_Code-Plugin-D97757?style=for-the-badge)](#-install)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

📖 **Full guide:** [Free SEO Plugin for Claude Code](https://webtoolsrealm.com/blog/free-seo-plugin-for-claude-code)

Built by an SEO consultant with 8+ years of client work, for people who'd rather type `/seo:technical-audit example.com` than click through five tools.

**No Claude Code?** Most checks are also free in your browser at **[webtoolsrealm.com](https://webtoolsrealm.com)**.

</div>

---

## ⚡ Install

Inside Claude Code:

```
/plugin marketplace add webtoolsrealm/claude-code-seo
/plugin install seo@webtoolsrealm
```

Requires Python 3.8+. The scripts install `requests`, `beautifulsoup4`, `lxml` and `dnspython` with pip the first time they're needed.

## 🧰 Slash commands

| Command | What it does | Browser version |
|---|---|---|
| `/seo:technical-audit example.com` | Full technical SEO audit with a score, prioritised fixes and a Markdown report | [All tools](https://webtoolsrealm.com) |
| `/seo:meta-audit <sitemap or URLs>` | Bulk-check titles, descriptions, H1s, canonicals, noindex and duplicates, and writes fixes | [HTTP Status Checker](https://webtoolsrealm.com/tool/http-status-code-checker) |
| `/seo:site-health example.com` | Uptime, SSL expiry, redirect chain, compression, security headers, DNS | [SSL Checker](https://webtoolsrealm.com/tool/ssl-checker) |
| `/seo:redirect-map old-urls.txt` | Maps old → new URLs and generates rules for Apache, Nginx, Laravel, WordPress and Cloudflare, then verifies them | [Redirect Checker](https://webtoolsrealm.com/tool/redirect-checker) |
| `/seo:schema FAQPage page.html` | Writes valid JSON-LD from real page content and adds it to your template | |
| `/seo:content-brief "keyword"` | Search intent, competitor gaps, outline, titles, FAQs and internal links | |
| `/seo:adsense-ready example.com` | Checks required pages, content depth and policy risks before you apply (or after a rejection) | [Website Status Checker](https://webtoolsrealm.com/tool/website-status-checker) |

You don't have to use the commands. Ask normally ("why isn't my site indexing?") and Claude picks the right skill.

## 🤖 Agents

Agents work on their own in a separate context, which suits bigger jobs:

| Agent | Use it for |
|---|---|
| `@agent-seo:technical-seo-auditor` | Complete audits and pre-launch checks |
| `@agent-seo:content-strategist` | Keyword clusters, topical maps, content refresh plans |
| `@agent-seo:schema-specialist` | Site-wide structured data and Search Console schema errors |
| `@agent-seo:migration-planner` | Domain moves, HTTPS moves, CMS switches and URL restructures |

## 🪝 Automatic on-page check

Every time Claude writes or edits an `.html` file, a hook checks it for:

- Missing or wrong-length title and meta description
- Zero or multiple H1s
- Missing canonical, viewport or `lang`
- Accidental `noindex`
- Images without alt text

Claude sees the problems and fixes them in the same turn. Partials and fragments are skipped. To turn it off, set `SEO_LINT_DISABLE=1`.

## 📏 SEO rules for your project

Copy [`examples/CLAUDE.md`](examples/CLAUDE.md) into your project so Claude follows on-page SEO rules whenever it writes pages or content.

## 💡 Example

```
> /seo:site-health example.com

| Status | Response | SSL        | Redirects | Compression | Missing headers |
|--------|----------|------------|-----------|-------------|-----------------|
| ✅ 200 | 452 ms   | ✅ 59 days | 0         | Brotli      | 2               |

1. Add Content-Security-Policy …
2. Add Permissions-Policy …
```

## 🌐 Free browser tools

Want these checks without a terminal? **[Web Tools Realm](https://webtoolsrealm.com)** has free, no-signup versions:

- [Website Status Checker](https://webtoolsrealm.com/tool/website-status-checker)
- [Redirect Checker](https://webtoolsrealm.com/tool/redirect-checker)
- [SSL Checker](https://webtoolsrealm.com/tool/ssl-checker)
- [HTTP Headers Parser](https://webtoolsrealm.com/tool/http-headers-parser)
- [HTTP Status Code Checker](https://webtoolsrealm.com/tool/http-status-code-checker)
- [DNS Lookup](https://webtoolsrealm.com/tool/dns-lookup)
- [Gzip Test](https://webtoolsrealm.com/tool/gzip-test)
- [Domain WHOIS Lookup](https://webtoolsrealm.com/tool/domain-whois)

📚 Guides on redirects, DNS and more on the [Web Tools Realm blog](https://webtoolsrealm.com/blog).

## 🔗 Related

- [seo-toolkit](https://github.com/webtoolsrealm/seo-toolkit): the lightweight version with no scripts or hooks, made for the Claude plugin directory
- [website-checker-cli](https://github.com/webtoolsrealm/website-checker-cli): the site checks as a standalone CLI and GitHub Action

## 🤝 Contributing

New skills, agents and fixes are welcome. Open an issue first for big changes. If this saved you time, **a ⭐ helps other SEOs find it.**

## License

MIT © [Web Tools Realm](https://webtoolsrealm.com)
