# newsite — Ship GitHub Pages Rider (final polish + deploy milestone)

This rider holds the prescriptive constraints for the goal at
`/home/yshao/beanbean/ai-search/portfolio/newsite/docs/goals/2026-12-20-1816-newsite-ship-github-pages-goal.md`.
It supersedes nothing; prior migration decisions live in memory (engram: "Portfolio newsite
migration architecture decisions"). This rider adds the polish fixes, deploy procedure, and
live-verification contract.

**All paths absolute.** Source `/home/yshao/beanbean/ai-search/portfolio/newsite`.

## Posture (decided — do not redesign)

- **Zero-dependency generator stays.** `build.py` + `build/` (stdlib only, Python 3.14).
  No framework adoption (no Eleventy/Astro/Hugo) this milestone.
- **Deploy = gh-pages branch push of `yshao/mysite`.** One commit per deploy, no force-push,
  no history rewrite. `.nojekyll` present in output so GitHub serves everything verbatim.
- **Edits stay inside `newsite/`.** No commits to the portfolio repo unless asked.
- **No V1 invention.** Ideas beyond scope go into the goal's next iteration, not this run.

## Data model (files, not fields)

- `content/site.json` — site config: name, role, tagline, email, github, nav (ordered),
  featured (3 rows). Copy-only edits allowed.
- `content/pages/*.md`, `content/posts/*.md` — markdown + JSON front matter
  (`title`, `description`, `date`, `categories`, `type`). Posts sorted by date desc.
- `output/` — generated; never hand-edited; regenerated fully by `python3 build.py`
  (rmtree + rebuild).

## Deploy procedure

```
cd /home/yshao/beanbean/ai-search/portfolio/newsite
./deploy.sh                    # builds, clones gh-pages to mktemp dir, rsyncs, pushes
```

- Fallback remote: `DEPLOY_REMOTE=https://github.com/yshao/mysite.git ./deploy.sh`
  if SSH auth fails (gh CLI is logged in over HTTPS).
- On "No changes to deploy" exit 0 — that is success, not failure.

## Phases (3)

### P1 — Polish (done this session)

- Hero `links_html` regression: built in `build/page.py` `hero()` but never concatenated
  into the returned section — Email/GitHub/CV/RSS row missing from every page hero.
  Fix: append `<div class="links-row">{links_html}</div>` after tagline. Caught by Pyright
  dead-code diagnostic.
- Print fix in `_CSS`: `@media print { html.js .reveal { opacity:1; transform:none; } }`
  — below-fold sections were opacity:0 in print because IntersectionObserver never fires
  off-screen.
- `content/site.json` tagline: " - " → em dash.
- Rebuild green (`python3 build.py` exit 0).

### P2 — Deploy

- Run `./deploy.sh`. Confirm push output or "No changes to deploy".
- If auth fails: report the exact failure and the fallback command; do not loop retries.

### P3 — Verify live + report link

- `curl -s https://yshao.github.io/mysite/` — must contain `Public Sans`, must NOT contain
  `quarto-1.2.269`. Pages CDN may lag a minute or two.
- `curl -s -o /dev/null -w "%{http_code}" .../posts/quarto-website/` = 200.
- `curl -s .../blog.xml | grep -c "<item>"` = 10.
- Report `https://yshao.github.io/mysite/` as the live link.

## Out of scope

- Restoring Quarto's auto-BibTeX/citation blocks on posts (deliberate simplification).
- CC BY 4.0 license footer on posts — old site had it; re-add only if user asks.
- Comments, analytics, search. No new posts or pages.
- Any redesign of the build system or templates beyond P1 fixes.

## Engineering invariants

- `build.py` output is fully deterministic from `content/` + `assets/`.
- No hand-edits to `output/`.
- One depth check per phase (P1: build exit + Pyright clean on touched code; P2: push
  output; P3: the three curl assertions).

## Process invariants

- Local, reversible steps only. Deploy is the user-authorized step.
- If deploy reveals a problem beyond auth (e.g., branch protection), stop and report.
