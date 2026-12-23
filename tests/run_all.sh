#!/usr/bin/env bash
# Build, then run every check. Exits non-zero on the first failure that matters.
#   one-time setup:  pip install -r tests/requirements.txt && python -m playwright install chromium && (cd tests && npm install)
set -euo pipefail
cd "$(dirname "$0")/.."
python3 src/build.py
echo "== logic (Node)"
node tests/daily_sets.js | tail -1          # five distinct categories a day, at most two country answers
node tests/questions.js | head -1           # every question well-formed, no duplicates
node tests/grading.js | tail -1             # typos accepted, near-misses nudged, other real places rejected
node tests/schedule.js | tail -1            # no question repeats for >100 days
echo "== browser"
python3 tests/flows.py | tail -2            # a full day of play, sheets, review, report, storage blocked
python3 tests/sweep.py 6 | tail -2          # every day, question, ending and sheet renders without bad text or errors
for s in 390x844 320x640 1280x800; do python3 tests/layout.py $s | grep -i errs | tail -1; done
python3 tests/help.py | tail -1             # How to play shows on the first visit only
python3 tests/ownsite.py | grep -i "errors"  # the play-meridian.io build: carry link, sign-in menu, report Send
for s in 402x874 1280x800; do python3 tests/boards.py $s | grep FAILS; done  # friends boards: invite, join, score, switch, leave
python3 tests/devices.py | grep FAILS   # one account on two devices: a finished day shows everywhere, counted once
python3 tests/motion.py | grep FAILS   # Reduce Motion on, or animations skipped: nothing stays invisible
python3 tests/scenarios.py | grep FAILS   # midnight with the tab open, two tabs, shared device, travel, board limit
python3 tests/clock.py | grep FAILS   # the question clock: starts on screen, runs while away or reloaded, at zero your typed answer counts
