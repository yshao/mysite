# newsite — CI GitHub Actions Rider (one-decision deploys)

Constraints for the goal at
`/home/yshao/beanbean/ai-search/portfolio/newsite/docs/goals/2026-12-20-1836-newsite-ci-github-actions-goal.md`.
Prior milestone's invariants (2026-12-20-1816 ship rider) hold.

**All paths absolute.** Source `/home/yshao/beanbean/ai-search/portfolio/newsite`.

## Posture (decided — do not redesign)

- **Branch layout of `yshao/mysite`:** `main` = old Quarto source, untouched;
  `source` = this generator's source (new); `gh-pages` = build output that Pages serves.
- **No third-party deploy actions** (no peaceiras etc.) — publish step is plain git inside
  the workflow, byte-for-byte the same rsync/commit/push logic as `deploy.sh`. One deploy
  behavior, two triggers.
- **No `git config` writes anywhere.** Identity: `git -c` flags. CI pushes use the
  workflow token; local pushes use gh's credential helper per command.
- **Edits stay inside `newsite/`.**

## Workflow contract (`.github/workflows/deploy.yml`)

```
on: push → branches [source]; workflow_dispatch
permissions: contents: write        # enough to push gh-pages
concurrency: pages-deploy, cancel-in-progress: false   # never abandon a half-deploy
steps:
  checkout (source) → setup-python 3.12 → python3 build.py
  → actions/checkout ref: gh-pages, path: gh-pages
  → rsync -a --delete ../output/ ./   (exclude .git)
  → exit 0 when no diff
  → commit "Site deploy <short-sha>" as github-actions[bot] → push origin gh-pages
```

- Python version 3.12: generator is stdlib-only; any 3.10+ works, 3.12 is the stable
  Actions image default neighborhood.
- `cancel-in-progress: false`: a canceled deploy leaves gh-pages inconsistent with source.

## Repo hygiene (publish boundary)

- `.gitignore`: `__pycache__/`, `output/`, `.claude/`, `.omc/`.
- Nothing under agent/tooling state dirs is ever tracked. Check `git ls-files` before
  any push.
- Secret scan before publish: no API keys/tokens/passwords in tracked files. The only
  contact surface is `content/site.json`'s public email.

## Phases

### P1 — CI wiring (done this session)

Depth checks passed: YAML parses (PyYAML safe_load), `git ls-files` shows zero
agent-state files, secret grep clean, two local commits on `source`
(`feat:` rebuild + `chore:` ignore agent state), remote `origin` →
`https://github.com/yshao/mysite.git`.

### P2 — Activate (the one decision, user-run)

```
git -c credential.helper='!gh auth git-credential' push -u origin source
```

(Plain `git push` works too once a credential helper exists.) Then:

```
gh run watch --exit-status        # from the repo, watches the deploy run
git ls-remote origin refs/heads/source
```

## Out of scope

- Replacing `main` or the old Quarto source.
- PR-based preview builds, Lighthouse CI, scheduled rebuilds.
- Changing Pages settings (still "deploy from branch: gh-pages").

## Invariants

- Live site: https://yshao.github.io/mysite/ — must serve after every run.
- `output/` is never committed to `source`.
- Deploys are append-only commits on gh-pages; no force-push, history preserved.
