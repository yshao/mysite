"""HTML page template — Swiss Modernism editorial design.

page() fills the {{placeholder}} skeleton; the other functions build the
main-content fragments composed by build.py.
"""

import html as _html

MATHJAX = r"""<script>MathJax = { tex: { inlineMath: [['\\(','\\)'], ['$','$']] } };</script>
<script async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>"""

_CSS = """
/* tokens */
:root {
  --bg:#FAFAF8; --surface:#FFFFFF; --ink:#1A1D21; --muted:#5B6472;
  --line:#E3E2DE; --accent:#A63056; --accent-bright:#E0517C;
  --code-bg:#F0F0EC;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  --sans:"Public Sans",system-ui,-apple-system,sans-serif;
  --serif:"Libre Bodoni",Georgia,serif;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg:#16171A; --surface:#1D1E22; --ink:#ECEAE4; --muted:#9AA1AC;
    --line:#2E2F34; --accent:#E0517C; --accent-bright:#E0517C;
    --code-bg:#24252A;
  }
}
/* base */
* { box-sizing:border-box; margin:0; }
html { color-scheme:light dark; }
body {
  background:var(--bg); color:var(--ink);
  font:400 1rem/1.65 var(--sans);
  padding:clamp(20px,5vw,48px);
  -webkit-font-smoothing:antialiased;
}
.wrap { max-width:1020px; margin:0 auto; }
.measure { max-width:68ch; }
:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }

/* motion */
@media (prefers-reduced-motion: no-preference) {
  body { animation:rise 300ms ease-out both; }
  html.js .reveal { opacity:0; transform:translateY(12px);
    transition:opacity 300ms ease-out, transform 300ms ease-out; }
  html.js .reveal.revealed { opacity:1; transform:none; }
}
@keyframes rise { from { opacity:0; transform:translateY(12px); } }
@media print { html.js .reveal { opacity:1; transform:none; } }

/* skip link + header */
.skip { position:absolute; left:16px; top:-64px; z-index:10;
  background:var(--surface); color:var(--ink);
  border:1px solid var(--line); padding:8px 16px;
  font-size:.85rem; text-decoration:none; }
.skip:focus { top:16px; }
.site-header { display:flex; flex-wrap:wrap; align-items:baseline;
  justify-content:space-between; gap:8px 32px;
  padding-bottom:16px; border-bottom:1px solid var(--line); }
.site-name { font:500 1.125rem var(--serif); color:var(--ink);
  text-decoration:none; transition:color .15s; }
.site-name:hover { color:var(--accent); }
.site-nav { display:flex; flex-wrap:wrap; gap:4px 20px; }
.site-nav a { color:var(--muted); text-decoration:none; font-size:.9rem;
  padding:2px 0; border-bottom:1px solid transparent;
  transition:color .15s, border-color .15s; }
.site-nav a:hover { color:var(--ink); }
.site-nav a[aria-current="page"] { color:var(--ink);
  border-bottom-color:var(--accent); }

/* mono labels */
.label { font-family:var(--mono); font-size:.75rem; letter-spacing:.06em;
  color:var(--muted); }
.section-label { margin:56px 0 12px; }

/* hero */
.hero { padding:96px 0 8px; }
.hero-name-row { display:flex; align-items:center; gap:24px; }
.portrait { width:72px; height:72px; border-radius:16px;
  border:1px solid var(--line); object-fit:cover; flex:none; }
.hero h1 { font:700 clamp(3rem,9vw,5.5rem)/1.02 var(--serif);
  letter-spacing:-0.02em; }
.tagline { max-width:60ch; font-size:1.15rem; color:var(--muted);
  margin-top:16px; }
.links-row { display:flex; flex-wrap:wrap; gap:4px 20px; margin-top:24px; }
.links-row a { color:var(--ink); font-weight:500; font-size:.95rem;
  text-decoration:none; border-bottom:1px solid var(--line);
  transition:color .15s, border-color .15s; }
.links-row a:hover { color:var(--accent); border-bottom-color:var(--accent); }

/* hairline list rows (featured, recent posts, blog index) */
.rows { border-top:1px solid var(--line); }
.row { display:grid; grid-template-columns:130px 1fr auto;
  column-gap:24px; row-gap:2px; align-items:baseline;
  padding:20px 0; border-bottom:1px solid var(--line);
  text-decoration:none; }
a.row:hover .row-title, a.row:hover .row-arrow { color:var(--accent); }
.row-label { grid-column:1; display:block; }
.row-cats { display:block; margin-top:2px; }
.row-title { grid-column:2; font:500 1.25rem/1.3 var(--serif);
  color:var(--ink); transition:color .15s; }
.row-desc { grid-column:2; color:var(--muted); font-size:.9rem; }
.row-arrow { grid-column:3; grid-row:1; color:var(--muted);
  transition:color .15s; }

/* two-column section index grid */
.section-grid { display:grid; grid-template-columns:1fr 1fr;
  column-gap:48px; }
.section-grid a { display:flex; justify-content:space-between;
  align-items:baseline; padding:12px 0;
  border-bottom:1px solid var(--line); color:var(--ink);
  text-decoration:none; font-weight:500; font-size:.95rem;
  transition:color .15s; }
.section-grid a:hover { color:var(--accent); }

/* page + article typography */
.article { padding:56px 0; }
.kicker { display:block; margin-bottom:12px; }
.page-title { font:700 clamp(2rem,4vw,2.75rem)/1.15 var(--serif);
  letter-spacing:-0.01em; margin:8px 0 0; }
.post-title { font:700 clamp(2rem,5vw,3rem)/1.1 var(--serif);
  letter-spacing:-0.01em; margin:8px 0 0; }
.post-meta { margin-bottom:16px; }
.article-body { max-width:68ch; margin-top:32px; }
.article-body p { margin-bottom:16px; }
.article-body h2 { font:500 1.5rem/1.3 var(--serif); margin:40px 0 12px; }
.article-body h3 { font:500 1.2rem/1.3 var(--serif); margin:32px 0 8px; }
.article-body h4 { font:600 1rem/1.4 var(--sans); margin:24px 0 8px; }
.article-body ul, .article-body ol { margin:0 0 16px; padding-left:1.5rem; }
.article-body li { margin-bottom:4px; }
.article-body a { color:var(--accent); text-decoration:none; }
.article-body a:hover { text-decoration:underline; }
.article-body blockquote { border-left:2px solid var(--accent);
  padding:2px 0 2px 20px; color:var(--muted); margin:0 0 16px; }
.article-body code { font-family:var(--mono); font-size:.875em;
  background:var(--code-bg); padding:2px 5px; border-radius:4px; }
.article-body pre { background:var(--code-bg); border:1px solid var(--line);
  padding:16px; overflow-x:auto; border-radius:8px; margin:0 0 16px; }
.article-body pre code { background:none; padding:0; font-size:.85rem; }
.article-body img { max-width:100%; border-radius:8px; }
.article-body hr { border:0; border-top:1px solid var(--line); margin:32px 0; }
.article-body table { border-collapse:collapse; margin:0 0 16px;
  font-size:.9rem; }
.article-body th, .article-body td { padding:8px 12px;
  border-bottom:1px solid var(--line); }
.article-body th { font-family:var(--mono); font-size:.75rem;
  font-weight:500; color:var(--muted); }

/* prev/next pager */
.pager { border-top:1px solid var(--line); margin-top:64px; max-width:68ch; }
.pager a { display:grid; grid-template-columns:90px 1fr; gap:24px;
  align-items:baseline; padding:16px 0;
  border-bottom:1px solid var(--line); text-decoration:none; }
.pager a:hover .pager-title { color:var(--accent); }
.pager-title { font:500 1.05rem var(--serif); color:var(--ink);
  transition:color .15s; }

/* footer */
.site-footer { margin-top:96px; padding-top:20px;
  border-top:1px solid var(--line); display:flex; flex-wrap:wrap;
  gap:8px 24px; font-family:var(--mono); font-size:.75rem;
  color:var(--muted); }
.site-footer a { color:var(--muted); text-decoration:none;
  transition:color .15s; }
.site-footer a:hover { color:var(--ink); }

/* responsive */
@media (max-width:640px) {
  .row { grid-template-columns:1fr auto; }
  .row-label, .row-desc { grid-column:1; }
  .row-title { grid-column:1; }
  .row-arrow { grid-column:2; grid-row:1; }
  .section-grid { grid-template-columns:1fr; }
  .pager a { grid-template-columns:1fr; gap:4px; }
}
"""

_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{page_title}}</title>
<meta name="description" content="{{description}}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#FAFAF8">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#16171A">
<link rel="canonical" href="{{canonical}}">
<meta property="og:title" content="{{og_title}}">
<meta property="og:description" content="{{description}}">
<meta property="og:type" content="{{og_type}}">
<meta property="og:url" content="{{canonical}}">
<meta property="og:image" content="{{og_image}}">
<meta name="twitter:card" content="summary_large_image">
{{mathjax_head}}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="alternate" type="application/rss+xml" title="RSS" href="{{root}}/blog.xml">
<link href="https://fonts.googleapis.com/css2?family=Libre+Bodoni:wght@400;500;700&family=Public+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>{{css}}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header wrap">
  <a class="site-name" href="{{root}}/index.html">{{site_name}}</a>
  <nav class="site-nav" aria-label="Main">{{nav_html}}</nav>
</header>
<main id="main">
{{main_html}}
</main>
{{footer_html}}
<script>document.documentElement.classList.add("js")</script>
<script>
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var els = document.querySelectorAll(".reveal");
  var fallback = function () {
    els.forEach(function (el) { el.classList.add("revealed"); });
  };
  if (!("IntersectionObserver" in window)) { fallback(); return; }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add("revealed"); io.unobserve(e.target); }
    });
  }, { rootMargin: "0px 0px -10% 0px" });
  els.forEach(function (el) { io.observe(el); });
})();
</script>
</body>
</html>
"""


def esc(s) -> str:
    return _html.escape(str(s), quote=True)


def page(vars: dict) -> str:
    out = _PAGE
    for k, v in vars.items():
        out = out.replace("{{" + k + "}}", str(v))
    return out


def nav(slugs, pages, root, current):
    if isinstance(slugs, dict):
        items = list(slugs.items())
    else:
        items = [(s, (_nav_page(s, pages) or {"title": s.title()})["title"]) for s in slugs]
    parts = []
    for slug, label in items:
        href = _page_href(slug, root)
        cur = ' aria-current="page"' if current == _page_file(slug) else ""
        parts.append(f'<a href="{href}"{cur}>{esc(label)}</a>')
    return "".join(parts)


def _nav_page(slug, pages):
    if slug in ("writing", "blog"):
        return pages.get("blog-index")
    return pages.get(slug)


def _page_href(slug, root):
    return f"{root}/{_page_file(slug)}"


def _page_file(slug):
    if slug == "index":
        return "index.html"
    if slug in ("writing", "blog", "blog-index"):
        return "blog.html"
    return slug + ".html"


def _row(label, title, desc, href, cats=None, arrow=True):
    cats_html = f'<span class="label row-cats">{esc(", ".join(cats))}</span>' if cats else ""
    arrow_html = '<span class="row-arrow" aria-hidden="true">→</span>' if arrow else ""
    return (
        f'<a class="row reveal" href="{esc(href)}">'
        f'<span class="label row-label">{esc(label)}</span>{cats_html}'
        f'<span class="row-title">{esc(title)}</span>'
        f'<span class="row-desc">{esc(desc)}</span>'
        f"{arrow_html}</a>"
    )


def hero(site, cv_href, root):
    name = esc(site["name"])
    portrait = (
        f'<img class="portrait" src="{root}/assets/img/headshot.jpg"'
        f' width="72" height="72" alt="Portrait of {name}">'
    )
    links = [
        ("Email", f"mailto:{esc(site['email'])}"),
        ("GitHub", esc(site["github"])),
        ("CV", esc(cv_href)),
        ("RSS", f"{root}/blog.xml"),
    ]
    links_html = "".join(f'<a href="{h}">{t}</a>' for t, h in links)
    return (
        '<section class="hero">'
        f'<p class="label hero-kicker">{esc(site["role"])}</p>'
        f'<div class="hero-name-row">{portrait}<h1>{name}</h1></div>'
        f'<p class="tagline">{esc(site["tagline"])}</p>'
        f'<div class="links-row">{links_html}</div>'
    )


def featured_rows(items, root):
    rows = "".join(_row(it["label"], it["title"], it["description"], it["href"]) for it in items[:3])
    return _home_section("Featured", f'<div class="rows">{rows}</div>')


def recent_posts_block(posts, root):
    rows = "".join(_row(p["date"], p["title"], p["description"], f"{root}/{p['url']}") for p in posts)
    return _home_section("Latest writing", f'<div class="rows">{rows}</div>')


def _home_section(label, inner):
    return (
        f'<section class="home-section reveal">'
        f'<h2 class="label section-label">{esc(label)}</h2>{inner}</section>'
    )


def section_grid(slugs, pages, root):
    links = []
    for slug in slugs:
        if slug in ("about", "index"):
            continue
        p = _nav_page(slug, pages)
        if not p:
            continue
        links.append(f'<a href="{_page_href(slug, root)}">{esc(p["title"])}</a>')
    return _home_section("Sections", f'<nav class="section-grid">{"".join(links)}</nav>')


def home_main(site, body_html, featured, recent, slugs, pages, cv_href, root):
    hero_html = hero(site, cv_href, root)
    body = f'<div class="article-body">{body_html}</div>' if body_html else ""
    grid = section_grid(slugs, pages, root)
    return hero_html + body + featured + recent + grid


def page_main(site_name, title, body_html):
    return (
        '<div class="article">'
        f'<header><p class="label kicker">{esc(site_name)}</p>'
        f'<h1 class="page-title">{esc(title)}</h1></header>'
        f'<div class="article-body">{body_html}</div></div>'
    )


def blog_main(site_name, title, posts, root):
    rows = "".join(
        _row(p["date"], p["title"], p["description"], f"{root}/{p['url']}", cats=p["categories"])
        for p in posts
    )
    return page_main(site_name, title, "") + f'<div class="rows">{rows}</div>'


def post_main(post, prev_post, next_post, root):
    meta = post["date"]
    if post["categories"]:
        meta += " · " + ", ".join(post["categories"])
    meta_html = f'<p class="label post-meta">{esc(meta)}</p>'
    title = f'<h1 class="post-title">{esc(post["title"])}</h1>'
    body = f'<div class="article-body">{post["body_html"]}</div>'
    pager = _pager(prev_post, next_post, root)
    return f'<div class="article">{meta_html}{title}{body}{pager}</div>'


def _pager(prev_post, next_post, root):
    rows = []
    if prev_post:
        href = f"{root}/{prev_post['url']}"
        rows.append(
            f'<a href="{href}"><span class="label">Previous</span>'
            f'<span class="pager-title">{esc(prev_post["title"])}</span></a>'
        )
    if next_post:
        href = f"{root}/{next_post['url']}"
        rows.append(
            f'<a href="{href}"><span class="label">Next</span>'
            f'<span class="pager-title">{esc(next_post["title"])}</span></a>'
        )
    if not rows:
        return ""
    return f'<nav class="pager" aria-label="More posts">{"".join(rows)}</nav>'


def footer(site, root):
    year = __import__("datetime").date.today().year
    parts = [f"<span>© {year} {esc(site['name'])}</span>"]
    for label, href in (
        ("Email", f"mailto:{esc(site['email'])}"),
        ("GitHub", esc(site["github"])),
        ("RSS", f"{root}/blog.xml"),
    ):
        parts.append(f'<a href="{href}">{label}</a>')
    return f'<footer class="site-footer wrap">{"".join(parts)}</footer>'