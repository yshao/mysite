#!/usr/bin/env python3
"""Build the static site. Stdlib only.

Usage: python3 build.py [--content DIR] [--out DIR] [--assets DIR]
"""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from build import page  # noqa: E402
from build.md import render as md  # noqa: E402


def parse_doc(path: Path):
    """Return (front_matter dict, body text) from a .md file."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    body = text
    stripped = text.lstrip()
    if stripped.startswith("---"):
        lines = stripped.splitlines()
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                meta = json.loads("\n".join(lines[1:idx]))
                body = "\n".join(lines[idx + 1:]).lstrip("\n")
                break
        else:
            raise SystemExit(f"{path}: front matter not closed with ---")
    return meta, body


def load_pages(content: Path):
    pages = {}
    pdir = content / "pages"
    if not pdir.is_dir():
        return pages
    for p in sorted(pdir.glob("*.md")):
        meta, body = parse_doc(p)
        pages[p.stem] = {
            "slug": p.stem,
            "title": meta.get("title", p.stem.title()),
            "description": meta.get("description", ""),
            "date": meta.get("date", ""),
            "categories": meta.get("categories", []),
            "body": body,
        }
    "index" in pages or print("note: content/pages/index.md missing; skipping home body", file=sys.stderr)
    return pages


def load_posts(content: Path):
    posts = []
    pdir = content / "posts"
    if not pdir.is_dir():
        note("no posts dir at " + str(pdir))
        return posts
    for p in sorted(pdir.glob("*.md")):
        meta, body = parse_doc(p)
        posts.append({
            "slug": p.stem,
            "title": meta.get("title", p.stem.title()),
            "description": meta.get("description", ""),
            "date": meta.get("date", ""),
            "categories": meta.get("categories", []),
            "url": f"posts/{p.stem}/",
            "body": body,
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def note(msg):
    print("note:", msg, file=sys.stderr)


def url_base(url):
    from urllib.parse import urlparse
    return urlparse(url).path.rstrip("/")


def fix_base(html_text, base):
    if base:
        html_text = re.sub(r'(src|href)="/', rf'\1="{base}/', html_text)
    return re.sub(r'(src|href)="(assets/)', rf'\1="{base or ""}/assets/', html_text)


def parse_args(argv):
    ap = argparse.ArgumentParser(description="Build the static site")
    ap.add_argument("--content", default=os.environ.get("SITE_CONTENT", str(BASE / "content")),
                    help="content dir (default: newsite/content)")
    ap.add_argument("--out", default=str(BASE / "output"),
                    help="output dir (default: newsite/output)")
    ap.add_argument("--assets", default=str(BASE / "assets"),
                    help="assets dir copied verbatim into output/ (default: newsite/assets)")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    content = Path(args.content).expanduser()
    out = Path(args.out).expanduser()
    assets = Path(args.assets).expanduser()

    site = json.loads((content / "site.json").read_text(encoding="utf-8"))
    pages = load_pages(content)
    posts = load_posts(content)

    # Attach rendered HTML
    base = site.get("base") or url_base(site.get("url", ""))
    for d in list(pages.values()) + posts:
        d["body_html"] = fix_base(md(d["body"]), base)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    # Home
    if "index" in pages:
        root = "."
        recent = page.recent_posts_block(posts[:3], root)
        featured = page.featured_rows(site.get("featured", []), root)
        cv_href = f"{root}/cv.html" if "cv" in pages else f"{root}/assets/docs/cv.pdf"
        home_main = page.home_main(
            site, pages["index"]["body_html"], featured, recent,
            site["nav"], pages, cv_href, root,
        )
        write_page(out, out / "index.html", site, home_main, root, "index.html", pages)
    else:
        note("no index page; skipping home")

    # Interior pages (not index, not the writing index)
    for p in pages.values():
        if p["slug"] in ("index", "blog-index", "blog"):
            continue
        root = "."
        main = page.page_main(site["name"], p["title"], p["body_html"])
        write_page(out, out / f"{p['slug']}.html", site, main, root, f"{p['slug']}.html", pages)

    # Blog index (accepts blog-index.md or blog.md)
    blog_page = pages.get("blog-index") or pages.get("blog")
    if blog_page:
        main = page.blog_main(site["name"], blog_page["title"], posts, ".")
        write_page(out, out / "blog.html", site, main, root=".", current="blog.html", pages=pages)

    # Posts
    for i, post in enumerate(posts):
        root = ".."
        out_dir = out / "posts" / post["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        prev_post = posts[i + 1] if i + 1 < len(posts) else None  # older
        next_post = posts[i - 1] if i > 0 else None  # newer
        body_has_math = "\\(" in post["body_html"] or "$$" in post["body_html"]
        main = page.post_main(post, prev_post, next_post, root)
        vars = common_vars(site, main, root, f"posts/{post['slug']}/index.html", pages)
        vars["page_title"] = f'{post["title"]} — {site["name"]}'
        vars["og_title"] = post["title"]
        vars["og_type"] = "article"
        vars["description"] = post["description"]
        vars["mathjax_head"] = page.MATHJAX if body_has_math else ""
        (out_dir / "index.html").write_text(page.page(vars), encoding="utf-8")
        note(f"posts/{post['slug']}/index.html")

    # RSS + extras
    rss = build_rss(site, posts)
    if rss:
        (out / "blog.xml").write_text(rss, encoding="utf-8")
        note("blog.xml")
    write_extras(site, out, pages)

    # Assets
    if assets.is_dir():
        dest = out / "assets"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(assets, dest)
        note("assets copied")

    note(f"done: {out}")


def write_page(out, path, site, main_html, root, current, pages):
    site_name = site["name"]
    slug = "blog-index" if current == "blog.html" else current.removesuffix(".html")
    slug = "blog-index" if slug == "blog" else slug
    src = pages.get(slug) or {}
    title = src.get("title", site_name)
    desc = src.get("description", "")
    vars = common_vars(site, main_html, root, current, pages)
    if current == "index.html":
        vars["page_title"] = f'{site_name} — {site.get("role", "")}'
    else:
        vars["page_title"] = f"{title} — {site_name}"
    vars["og_title"] = title
    vars["og_type"] = "website"
    vars["description"] = desc
    path.write_text(page.page(vars), encoding="utf-8")
    note(str(path.relative_to(out)))


def common_vars(site, main_html, root, current, pages):
    base = site["url"].rstrip("/")
    page_path = "" if current == "index.html" else current
    return {
        "page_title": site["name"],
        "og_title": site["name"],
        "og_type": "website",
        "og_image": f'{base}/assets/img/social-card.jpg',
        "canonical": f"{base}/{page_path}",
        "description": "",
        "site_name": page.esc(site["name"]),
        "root": root,
        "nav_html": page.nav(site["nav"], pages, root, current),
        "main_html": main_html,
        "footer_html": page.footer(site, root),
        "mathjax_head": "",
        "css": page._CSS,
    }


def build_rss(site, posts):
    if not posts:
        return ""
    from xml.sax.saxutils import escape as xesc

    base = site["url"].rstrip("/")
    items = []
    for p in posts:
        link = f'{base}/{p["url"]}'
        date_iso = p["date"] or "1970-01-01"
        d = datetime.strptime(date_iso, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        ts = format_datetime(d, usegmt=True)
        desc = p["description"] or _plain_text(p["body_html"])[:300]
        items.append(
            f"<item><title>{xesc(p['title'])}</title>"
            f"<link>{xesc(link)}</link>"
            f"<pubDate>{ts}</pubDate>"
            f"<description>{xesc(desc)}</description></item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<rss version="2.0"><channel><title>{xesc(site["name"] + " — Writing")}</title>'
        f"<link>{xesc(base + '/blog.html')}</link>"
        f'<description>{xesc(site["tagline"])}</description>'
        + "".join(items) + "</channel></rss>"
    )


def _plain_text(html_text):
    text = re.sub(r"<[^>]+>", " ", html_text)
    return re.sub(r"\s+", " ", text).strip()


def write_extras(site, out, pages):
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    main = (
        '<div class="article"><header>'
        '<p class="label kicker">404</p>'
        '<h1 class="page-title">Nothing at this address</h1></header>'
        f'<div class="article-body"><p><a href="{page._page_href("index", ".")}">'
        "Back to the home page</a></p></div></div>"
    )
    vars = common_vars(site, main, ".", "404.html", pages)
    vars["page_title"] = f'Page not found — {site["name"]}'
    vars["description"] = "Page not found."
    (out / "404.html").write_text(page.page(vars), encoding="utf-8")


if __name__ == "__main__":
    main()