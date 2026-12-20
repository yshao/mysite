GOAL: Ship the rebuilt portfolio site — final polish, GitHub Pages deployment, and live verification of https://yshao.github.io/mysite/ serving the new generator's output.

**Read first.**

- `/home/yshao/beanbean/ai-search/portfolio/newsite/README.md` — how to edit, build, deploy.
- `/home/yshao/beanbean/ai-search/portfolio/newsite/docs/goals/2026-12-20-1816-newsite-ship-github-pages-rider.md` — phases, checks, scope.
- `/tmp/oldsite/` — shallow clone of the old Quarto gh-pages site used for content parity (disposable).

**Posture.** Zero-dependency stdlib Python generator stays as built. No schema changes to
`content/site.json` beyond copy edits. Edits inside `newsite/`. Deploy is a single
`./deploy.sh` run; no force-push; gh-pages history preserved (one new commit per deploy).

**What was verified before this goal.**

- Content parity: all 10 old posts present in `content/posts/`; sentence-level diff against
  the gh-pages clone shows only Quarto boilerplate (BibTeX block, CC-reuse line, canonical
  URL) not migrated — deliberate.
- Build green: `python3 build.py` regenerates 8 pages + 10 post pages + blog.xml + 404.html.
- Design pass (ui-ux-pro-max checklist): contrast, dark mode, skip link, focus-visible,
  reduced-motion, mobile 390px, no slop patterns. Screenshots at /tmp/shots/.

**Phases.** Three.

1. **P1 Polish.** Fix hero links-row regression (links_html built but never concatenated —
   restored Email/GitHub/CV/RSS under the tagline). Print-media rule so .reveal content is
   visible in print. Tagline em-dash. Rebuild green.
2. **P2 Deploy.** `./deploy.sh` builds and pushes output/ to gh-pages of yshao/mysite.
   Auth: gh CLI logged in as yshao (HTTPS) or SSH id_ed25519. Push may be visible; user
   already authorized deployment in the original request ("deployment ready to github.io
   and show a link").
3. **P3 Verify + link.** curl the live URL, confirm generator metadata no longer says
   quarto, confirm a post URL and blog.xml resolve. Report the link.

**Verification.**

- `python3 build.py` exits 0 before deploy.
- After push: `curl -s https://yshao.github.io/mysite/` contains `Public Sans` (new CSS)
  and not `quarto-1.2.269`.
- `curl -s https://yshao.github.io/mysite/posts/quarto-website/` returns 200.
- `curl -s https://yshao.github.io/mysite/blog.xml` is valid RSS with 10 items.

**Stop when** live URL serves the new build, post URL and RSS resolve, link reported to
the user. Do not commit to the portfolio repo unless asked.
