# HORIX family releases: every Tuesday evening

Changes to the HORIX family (HORIX, HORIX Vectors, HORIX Light, HORIX Layout, HORIX One, the
Launcher, horix.si) ship together once a week, on Tuesday evening (Cairo), as Saber Group decided on 2026-10-25 (Thursday until 2026-11-10; moved to Tuesday on 2026-11-11, starting 2026-11-17).

## During the week

- All the week's work goes into one pull request against `claude/nice-shannon-7w6xo5`, the
  "weekly update". Nothing reaches users until it is merged.
- HORIX One needs no separate work: it is built from the same sources and patches as HORIX,
  HORIX Vectors and HORIX Layout (apps/horix-one/native/prepare.sh, apps/horix-one/build.sh), so
  every change to those apps is in HORIX One's next build.
- Each change is built and tried (CI, plus screenshots for anything visible) before Tuesday.

## On Tuesday evening

1. Bump the VERSION of every app the week changed (HORIX One whenever HORIX, Vectors or Layout
   changed; the Launcher when its catalog changed).
2. Build the candidate web and desktop packages on the PR branch before merging. Use the manual
   workflows for Desktop HORIX, Deploy HORIX, Desktop Horix Vectors, Light and Layout, and HORIX
   One (`release: false`). On the PR branch these runs retain artifacts for smoke tests.
3. Once the builds and smoke tests pass, merge. That one merge publishes everything:
   - the web apps: vectors / light / layout / one.horix.live (horix.live and horix.si by
     running "Deploy HORIX" (deploy-sg-ps.yml) from the Actions tab: it no longer runs on every
     push, to save Actions minutes);
   - the desktop releases: Vectors, Light and Layout (desktop-horix-family.yml), and HORIX One
     (horix-one.yml), on their VERSION changes; HORIX by running "Desktop HORIX"
     (desktop-sg-ps.yml) from the Actions tab;
   - the Mac downloads on horix.si/mac and the Launcher feed, after the releases.
   Merge with a commit message of your own (the PR title): a squash merge otherwise lists every
   commit's message, and a "[skip ci]" in any of them stops every workflow the merge should run.
4. Don't merge anything else while HORIX One's release run is going: a newer push to the branch
   cancels it (its concurrency group), and the new run would not release.
5. GitHub runs only two macOS jobs at a time for this account, and a job that waits about 15
   minutes for a Mac is cancelled. If one is, re-run its failed jobs once a Mac is free (a re-run
   adds its files to the release it already made).
6. Check every site and download live, then send the week's summary.

## Urgent fixes

A fix for something broken for users ships right away, outside the Tuesday update.

## Languages: Arabic and English only

HORIX is for Arabic and English speakers (Saber Group's decision of 2026-11-05). When bringing in
a new upstream (ArtCraft) version:

- Don't spend work on what serves only other languages: interface translations other than
  Arabic and English, hyphenation patterns, East Asian type settings, and the like. Take
  whatever helps Arabic and English users (tools, file formats, speed, right-to-left text).
- The interface language menu in every app offers English and العربية only. Keep upstream's
  other translations in the code (hidden), so each upgrade doesn't fight upstream over them.

## Bumping the ArtCraft sources (what the 2026-11-13 bump taught)

- Port each app in its own scratch repo (apps/*/patches/README.md says how), then rebuild HORIX One
  last: it needs all three trees to agree (apps/horix-one/README.md).
- HORIX One's `[patch.crates-io]` points every PDF crate (krilla, hayro-*, linesweeper) at the newest
  craft-libs revision any of the three apps uses. If the vendored APIs change, pin `craft-pdf`
  to that revision in each persona too, then regenerate One's lockfile and check the native build.
- PhotoCraft keeps its translations in the separate `craft-i18n` repo. HORIX embeds only Arabic from
  `archive/photocraft/craft-i18n-<rev>-ar.tar.gz`; when upstream moves `craft-i18n.rev`, run
  `apps/sg-ps/tools/pack_i18n.sh <rev>` (the build says so).
- Upstream's own UI tests that expect other languages, or run under Home, fail on purpose; CI builds the
  apps and does not run them. Run the HORIX patches' own tests instead.
- Push working-branch commits with `[skip ci]` while porting; the pull request's last commit must not
  carry it, or its checks never start.
