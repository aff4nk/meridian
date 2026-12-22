# Meridian

A daily geography game. Five questions a day; every right answer sails your ship along a real voyage.
New voyage every midnight.

**Play:** https://play-meridian.io

## For maintainers

Everything is built from `src/`: `python3 src/build.py`, then `bash tests/run_all.sh`.
Pushing to `main` deploys `site/` to play-meridian.io. The full guide, including the design rules and the
Firebase notes, is in [CLAUDE.md](CLAUDE.md).

Map data: Natural Earth (public domain). Fonts: Bricolage Grotesque and Unbounded (SIL Open Font License).
