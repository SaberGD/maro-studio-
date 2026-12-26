# HORIX Cut 0.21.1

Saber Group video editor preview for Windows x64, Apple Silicon and [the web](https://cut.horix.live/).
Based on [FilmCraft](https://github.com/storytold/filmcraft/tree/b2853f13f27f3bafdaf96666f9c5f121bf98f7df).
Keep the original attribution, licenses and font notices in redistributed builds.

Run the HORIX Cut preview workflow for native artifacts. It checks out the pinned source,
runs `python3 -I apps/horix-cut/rebrand.py source` on a clean copy, builds the locked
Rust workspace and runs package.sh. Release archives use horix-cut.exe and portable.txt
at ZIP root on Windows. macOS builds have an ad hoc signature without notarization.

The HORIX Cut web workflow builds WebAssembly with the native video thread pool disabled.
Only runs from the default branch deploy to cut.horix.live. Smoke test with a short
MP4 by creating a sequence, splitting at one second and exporting H.264.
Keep local copies of projects and media.

For desktop automation see [HORIX Connect](../../integrations/horix-mcp/README.md).
