# newsite

Static personal site for Beanbean — portfolio, research pages, and writing.
Redesign of the old Quarto site at yshao.github.io/mysite, same content, new design.

## Edit the site

1. Content lives in `content/` as markdown with a small JSON front-matter block (`title`, `description`, `date`, `categories`, `type: post|page`).
2. Run `python3 build.py` — regenerates every page in `output/`.
3. Check locally: `python3 -m http.server -d output 8000`, open http://localhost:8000.

## Structure

```
content/site.json   site config: name, links, nav order
content/pages/*.md  about, research, publications, books, demos, cv
content/posts/*.md  blog posts, sorted by date
build/              markdown renderer + templates (stdlib only, no dependencies)
assets/             headshot, PDFs, post figures (copied verbatim into output/)
```

## Deploy

GitHub Pages on `yshao/mysite` serves the `gh-pages` branch root.
Live at https://yshao.github.io/mysite/

**Automatic (preferred):** push the source branch and GitHub Actions does the rest —
build, sync, publish:

```
git push
```

Workflow: `.github/workflows/deploy.yml` (runs on pushes to `source`, or manually via
"Run workflow"). `main` keeps the old Quarto source, untouched.

**Manual fallback (no CI):**

```
./deploy.sh
```

This machine has no global git identity, so both paths set the commit identity per
command (`git -c user.name=…`) instead of relying on `git config`.
