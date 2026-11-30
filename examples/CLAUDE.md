# SEO rules for this project

Copy this file into your project root (or merge it into your existing CLAUDE.md) so Claude follows these rules whenever it writes pages or content.

## Every indexable page
- One `<title>`, 30–60 characters, primary keyword near the start, brand at the end.
- One `<meta name="description">`, 70–160 characters, written to earn the click.
- Exactly one `<h1>`; headings in order (H2 → H3), no skipped levels.
- A self-referencing `<link rel="canonical">` with an absolute URL.
- `<html lang="…">` and `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Descriptive `alt` text on every meaningful image; `alt=""` on decorative ones.
- Never ship `noindex` to production by accident; staging only.

## URLs and links
- Lowercase, hyphenated, short, no dates unless the content is time-bound.
- Internal links use descriptive anchor text, never "click here".
- When a URL changes, add a single-hop 301 to the new URL and update internal links.

## Content
- Match search intent before word count.
- Answer the main question in the first paragraph.
- No keyword stuffing, no filler, no invented statistics or quotes.
- Add JSON-LD for the page type (Article, FAQPage, Product, LocalBusiness…), using only facts visible on the page.

## Performance
- Compress images (WebP/AVIF), set width and height to avoid layout shift.
- Enable Gzip or Brotli on the server.

## Checking your work
- `/seo:meta-audit <url>` after publishing
- `/seo:site-health <domain>` after server or DNS changes
- Free browser tools: https://webtoolsrealm.com
