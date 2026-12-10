#!/usr/bin/env python3
"""Site audit crawler: the "continuous audits" part of the SEO agent.

Crawls a site (sitemap first, then internal links), checks each page for the
on-page and technical issues the agent can fix, and writes:
  reports/audit-YYYY-MM-DD.json   machine-readable findings
  reports/audit-YYYY-MM-DD.md     human summary, grouped by severity

Usage:
  python3 scripts/audit.py --config site.yaml [--max-pages 300]
  python3 scripts/audit.py --config site.yaml --local public   # audit built files, no network
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys
import time
import urllib.parse as up
from collections import Counter, defaultdict

import requests
import yaml
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; SEOAgentAudit/1.0)"
TITLE_MIN, TITLE_MAX = 30, 60
DESC_MIN, DESC_MAX = 70, 160
THIN_WORDS = 300
SLOW_SECONDS = 2.5
BIG_IMAGE_BYTES = 300_000


class LocalResponse:
    def __init__(self, status, body=b"", ctype="text/html", url=""):
        self.status_code, self.content, self.url = status, body, url
        self.headers = {"content-type": ctype, "content-length": str(len(body))}

    @property
    def text(self):
        return self.content.decode("utf-8", "replace")


class LocalSession:
    """Serves URLs of the live site from a local folder of built files, so the
    audit can run where the live site can't be reached (or before deploy)."""

    TYPES = {".html": "text/html", ".xml": "application/xml", ".txt": "text/plain"}

    def __init__(self, root, base):
        self.root, self.base = pathlib.Path(root), base
        self.headers = {}

    def _file(self, url):
        path = up.urlsplit(url).path.lstrip("/")
        f = self.root / path
        if f.is_dir() or path == "":
            f = f / "index.html"
        elif not f.suffix and (self.root / (path + ".html")).exists():
            f = self.root / (path + ".html")
        return f

    def get(self, url, **_):
        if not same_site(url, up.urlsplit(self.base).netloc.lower().removeprefix("www.")):
            return LocalResponse(200, b"", "text/plain", url)  # external: not checked locally
        f = self._file(url)
        if not f.exists():
            return LocalResponse(404, b"", "text/plain", url)
        return LocalResponse(200, f.read_bytes(), self.TYPES.get(f.suffix, "application/octet-stream"), url)

    head = get


def norm(url):
    p = up.urlsplit(url)
    path = p.path or "/"
    return up.urlunsplit((p.scheme, p.netloc.lower(), path, p.query, ""))


def same_site(url, host):
    return up.urlsplit(url).netloc.lower().removeprefix("www.") == host


def sitemap_urls(session, base, limit):
    urls, queue, seen = [], [up.urljoin(base, "/sitemap.xml")], set()
    try:
        robots = session.get(up.urljoin(base, "/robots.txt"), timeout=15).text
        queue += re.findall(r"(?im)^sitemap:\s*(\S+)", robots)
    except requests.RequestException:
        pass
    while queue and len(urls) < limit:
        sm = queue.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        try:
            r = session.get(sm, timeout=20)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.content, "xml")
        except Exception:
            continue
        for loc in soup.select("sitemap > loc"):
            queue.append(loc.text.strip())
        for loc in soup.select("url > loc"):
            urls.append(loc.text.strip())
    return urls[:limit]


def check_page(session, url, host, issues, link_index, image_cache):
    t0 = time.time()
    try:
        r = session.get(url, timeout=25, allow_redirects=True)
    except requests.RequestException as e:
        issues.append(dict(url=url, severity="high", type="fetch_error", detail=str(e)))
        return [], None
    elapsed = time.time() - t0
    if r.status_code >= 400:
        issues.append(dict(url=url, severity="high", type="http_error", detail=r.status_code))
        return [], None
    if "text/html" not in r.headers.get("content-type", ""):
        return [], None

    soup = BeautifulSoup(r.text, "html.parser")
    add = lambda sev, typ, detail="": issues.append(dict(url=url, severity=sev, type=typ, detail=detail))

    robots_meta = (soup.find("meta", attrs={"name": "robots"}) or {}).get("content", "")
    if "noindex" in robots_meta.lower():
        add("medium", "noindex", robots_meta)

    title = (soup.title.string or "").strip() if soup.title else ""
    if not title:
        add("high", "missing_title")
    elif not TITLE_MIN <= len(title) <= TITLE_MAX:
        add("low", "title_length", f"{len(title)} chars: {title}")

    desc = (soup.find("meta", attrs={"name": "description"}) or {}).get("content", "").strip()
    if not desc:
        add("high", "missing_meta_description")
    elif not DESC_MIN <= len(desc) <= DESC_MAX:
        add("low", "meta_description_length", f"{len(desc)} chars")

    h1s = soup.find_all("h1")
    if len(h1s) == 0:
        add("medium", "missing_h1")
    elif len(h1s) > 1:
        add("low", "multiple_h1", len(h1s))

    canon = soup.find("link", rel="canonical")
    if not canon:
        add("low", "missing_canonical")
    elif norm(up.urljoin(url, canon.get("href", ""))) != norm(r.url):
        add("info", "canonical_points_elsewhere", canon.get("href"))

    if not soup.find("meta", attrs={"property": "og:title"}):
        add("low", "missing_open_graph")

    schemas = []
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or "")
            items = data if isinstance(data, list) else data.get("@graph", [data])
            schemas += [i.get("@type") for i in items if isinstance(i, dict)]
        except Exception:
            add("medium", "invalid_json_ld")
    if not schemas:
        add("medium", "missing_schema", "no JSON-LD found")
    has_faq_markup = any("FAQPage" in str(t) for t in schemas)

    text = soup.get_text(" ", strip=True)
    words = len(text.split())
    if words < THIN_WORDS:
        add("medium", "thin_content", f"{words} words")

    question_heads = [h.get_text(strip=True) for h in soup.find_all(["h2", "h3", "h4", "summary", "dt"])
                      if h.get_text(strip=True).endswith("?")]
    if question_heads and not has_faq_markup:
        add("low", "faq_without_schema", f"{len(question_heads)} question headings")
    if not question_heads and not has_faq_markup:
        add("info", "no_answer_blocks", "no question-style headings for AI answers")

    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue
        src = up.urljoin(url, src)
        if not img.get("alt"):
            add("low", "image_missing_alt", src)
        if same_site(src, host) and src not in image_cache:
            try:
                h = session.head(src, timeout=10, allow_redirects=True)
                image_cache[src] = int(h.headers.get("content-length", 0))
            except requests.RequestException:
                image_cache[src] = 0
        if image_cache.get(src, 0) > BIG_IMAGE_BYTES:
            add("medium", "large_image", f"{image_cache[src]//1024} KB {src}")

    if elapsed > SLOW_SECONDS and isinstance(session, requests.Session):
        add("medium", "slow_response", f"{elapsed:.1f}s")

    out = []
    for a in soup.find_all("a", href=True):
        href = up.urljoin(url, a["href"])
        if href.startswith(("mailto:", "tel:", "javascript:")):
            continue
        link_index[norm(href)].add(url)
        if same_site(href, host):
            out.append(norm(href))
    return out, dict(url=url, title=title, description=desc, words=words, schema=schemas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="site.yaml")
    ap.add_argument("--max-pages", type=int, default=300)
    ap.add_argument("--out", default="reports")
    ap.add_argument("--local", help="folder of built site files to audit instead of fetching the live site")
    a = ap.parse_args()

    cfg = yaml.safe_load(open(a.config))
    base = cfg["site"]["url"].rstrip("/") + "/"
    host = up.urlsplit(base).netloc.lower().removeprefix("www.")
    if a.local:
        s = LocalSession(a.local, base)
    else:
        s = requests.Session()
        s.headers["User-Agent"] = UA

    queue = [norm(base)] + [norm(u) for u in sitemap_urls(s, base, a.max_pages)]
    seen, pages, issues = set(), [], []
    link_index, image_cache = defaultdict(set), {}
    while queue and len(seen) < a.max_pages:
        url = queue.pop(0)
        if url in seen or not same_site(url, host):
            continue
        if re.search(r"\.(pdf|jpe?g|png|gif|webp|svg|zip|mp4|css|js)$", url, re.I):
            continue
        seen.add(url)
        links, page = check_page(s, url, host, issues, link_index, image_cache)
        if page:
            pages.append(page)
        queue += [l for l in links if l not in seen]

    # Broken internal links: linked-to URLs we fetched and that errored.
    errored = {i["url"] for i in issues if i["type"] in ("http_error", "fetch_error")}
    for target in errored:
        for src in link_index.get(target, []):
            issues.append(dict(url=src, severity="high", type="broken_internal_link", detail=target))

    # Duplicate titles / descriptions across pages.
    for field in ("title", "description"):
        c = Counter(p[field] for p in pages if p[field])
        for val, n in c.items():
            if n > 1:
                for p in pages:
                    if p[field] == val:
                        issues.append(dict(url=p["url"], severity="medium", type=f"duplicate_{field}", detail=f"shared by {n} pages"))

    # AI-readability signals at site level.
    for path, typ in (("/llms.txt", "missing_llms_txt"),):
        try:
            if s.get(up.urljoin(base, path), timeout=10).status_code != 200:
                issues.append(dict(url=base, severity="medium", type=typ, detail="no LLM-readable site index"))
        except requests.RequestException:
            pass

    today = dt.date.today().isoformat()
    outdir = pathlib.Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    result = dict(site=base, date=today, pages_crawled=len(pages), pages=pages, issues=issues)
    (outdir / f"audit-{today}.json").write_text(json.dumps(result, indent=2))

    order = ["high", "medium", "low", "info"]
    by_type = defaultdict(list)
    for i in issues:
        by_type[(i["severity"], i["type"])].append(i)
    lines = [f"# SEO audit: {base}", "", f"{today} · {len(pages)} pages crawled · {len(issues)} findings", ""]
    for sev in order:
        groups = [(k, v) for k, v in by_type.items() if k[0] == sev]
        if not groups:
            continue
        lines += [f"## {sev.title()} ({sum(len(v) for _, v in groups)})", ""]
        for (_, typ), items in sorted(groups, key=lambda kv: -len(kv[1])):
            lines.append(f"- **{typ}** on {len(items)} page(s)")
            for i in items[:5]:
                lines.append(f"  - {i['url']} {('· ' + str(i['detail'])) if i['detail'] else ''}")
            if len(items) > 5:
                lines.append(f"  - …and {len(items) - 5} more")
        lines.append("")
    (outdir / f"audit-{today}.md").write_text("\n".join(lines))
    print("\n".join(lines[:3]))
    print(f"Wrote {outdir}/audit-{today}.json and .md")


if __name__ == "__main__":
    sys.exit(main())
