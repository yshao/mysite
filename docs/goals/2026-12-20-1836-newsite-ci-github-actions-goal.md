GOAL: Make future deploys one-decision — a `git push` of the `source` branch triggers a
GitHub Actions workflow that builds the site and publishes it to gh-pages, with the
manual `./deploy.sh` kept as a no-CI fallback.

**Read first.**

- `/home/yshao/beanbean/ai-search/portfolio/newsite/README.md` — deploy section.
- `/home/yshao/beanbean/ai-search/portfolio/newsite/docs/goals/2026-12-20-1816-newsite-ship-github-pages-rider.md` — prior milestone, invariants hold.
- `/home/yshao/beanbean/ai-search/portfolio/newsite/.github/workflows/deploy.yml` — the workflow.

**Posture.** Same zero-dependency generator. Remote repo `yshao/mysite` gains a `source`
branch (this site's source); `main` keeps the old Quarto source untouched; `gh-pages`
keeps serving. No third-party deploy actions — the publish step is plain git, mirroring
deploy.sh, so local and CI deploys behave identically. No git config writes: identity
via `git -c` flags.

**Phases.** Two.

1. **P1 CI wiring (done).** `.github/workflows/deploy.yml`: on push to `source` (or
   manual dispatch) → setup-python 3.12 → `python3 build.py` → checkout gh-pages into a
   subdir → rsync `output/` → no-change short-circuit → commit as
   `github-actions[bot]` → push. `permissions: contents: write`, concurrency group
   `pages-deploy`. Repo initialized on `source` with `.gitignore` for `output/`,
   `__pycache__/`, `.claude/`, `.omc/`; agent-state files excluded before publish;
   secret scan clean; YAML validated.
2. **P2 Activate (user's one decision).** `git push -u origin source` — then watch the
   run go green and confirm gh-pages shows the bot commit.

**Verification.**

- YAML parses; tracked files contain no secrets or token strings.
- After push: `gh run list --workflow deploy.yml` shows a completed, successful run.
- `git ls-remote` shows `source` branch; gh-pages tip authored by `github-actions[bot]`
  (content identical → run logs "No changes to deploy", which is success).
- Live site still https://yshao.github.io/mysite/ serving the new build.

**Stop when** the first Actions run completes green and the push command is documented
in the README. Nothing else changes.
