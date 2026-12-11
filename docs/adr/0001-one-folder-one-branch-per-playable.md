# ADR-0001: One folder, one branch, one worktree per playable

Status: Accepted (2026-12-11)

## Context
The repo holds several playables. The first Google Ads build went into a generic `google-ads/` folder and had to be moved to `google-ads-ingame/` once Cups and DoubleWheels arrived (commit 816cdca). In the `cups` worktree the owner opened the root `index.html` expecting cups and got the TikTok wheels.

## Decision
- Each playable lives in `google-ads-<name>/` (lowercase): `index.html` (built), the upload zip, and `build/` (`template.html`, `build.py`, `prep_assets.py`, `assets/`).
- Figma downloads and scratch go to `_src/<name>/` and `out/` (both gitignored). Nothing at a drive root or in the home folder.
- New work starts from `template/` (copy the folder, rename).
- Branch `design-mkt-1/<Name>` cut from a fresh `origin/main`, one Orca worktree per playable, PR, merge commit. A worktree talks only about its own playable.
- GitHub Pages serves `main` only: the preview link https://mkt-sls.github.io/winboss-playable/google-ads-<name>/ works after the merge.

## Errors this prevents
- Generic folder names (`google-ads/`).
- Branch `design-mkt-1/double-wheels` (d000edc) was cut from an old main: merging it as is would delete `google-ads-giftbox/` and revert six Cups fixes. Always `git fetch` and branch from current `origin/main`; rebase before the PR.
