# Meridian: maintainer guide

Meridian is a daily geography game: five typed geography-bee questions a day, and every right answer sails a ship
along a real historical voyage or a port-to-port leg. Owner: Affan. Live at https://play-meridian.io, plus two
claude.ai artifacts (below). Friends play it daily, so treat every publish as production.

## Layout

| path | what |
|---|---|
| `src/template.html` | the whole game in one file: markup, CSS, script, map data. `/*QDATA*/` marks where the questions go. |
| `src/questions.js` | the question bank (`Q` rows: `[level, category, question, "answer\|alt\|alt", fact, "near\|near", 0/1]`) and `CLUES` |
| `src/build.py` | builds everything below |
| `site/` | what GitHub Pages serves at play-meridian.io (`site/index.html` is generated; commit it) |
| `build/` | generated, not committed: `game/index.html`, `studio/index.html` (claude.ai builds), `game.js` (for Node tests) |
| `tests/` | Node logic tests + Playwright browser tests; `tests/run_all.sh` runs them all |
| `tools/geo/` | rebuild the map's islands, deserts and ice from Natural Earth (see its README) |
| `tools/brand/` | regenerate the app icons and the link-preview images: `og.py` (the game) and `invite.py` (board invites, two ships) |
| `firestore.rules` | Firestore security rules. The owner pastes these into the Firebase console (Firestore Database → Rules → Publish) |
| `.github/workflows/pages.yml` | deploys `site/` on every push to `main`; also self-hosts Google's sign-in helper at `/__/auth/` |

## Everyday loop

```
# edit src/template.html and/or src/questions.js, bump VER in the template (const VER='vNN')
python3 src/build.py
bash tests/run_all.sh > /tmp/suite.txt 2>&1   # ~12 min; must be clean: FAILS [], BAD 0, ERRS 0, errs []
git add -A && git commit -m "vNN: what changed" && git push    # play-meridian.io updates in about a minute
```

Then republish the two claude.ai artifacts with the Artifact tools (`publish_files`, `shared_live: "public"`,
`artifact_title` exactly as below, `base_version` from `get_artifact`):

| artifact | slug | title | files |
|---|---|---|---|
| public game | `0cd88f4d-0c08-4965-9a35-50cf1e0012a8` | `Meridian · Daily Geography Bee` | `index.html` ← `build/game/index.html` (and `og.png` ← `site/og.png` when it changes) |
| owner Studio | `328bbd2e-fe91-43ca-ac24-5d69dd2e98a4` | `Meridian Studio · owner build` | `index.html` ← `build/studio/index.html` |

Adding questions: append rows to `src/questions.js` with a clue each, rebuild, then `NEWN=<how many> node tests/new_questions.js`
(must say "no problems": every alternative accepted, near answers nudged, no answer accepted for another question)
and `node tests/schedule.js` (firstRepeatDay should go up). Days already played are pinned in `PIN`, so new questions only
change future days.

Test setup on a fresh machine: `pip install -r tests/requirements.txt && python -m playwright install chromium && (cd tests && npm install)`.
Visual checks: `python3 tests/mapgal.py tests/out/maps.png 6,7,8 402x230 mid2,end5` renders maps for days/states.

## How the game decides things

- **Days.** Day 0 is 15 Dec 2026 (UTC). `pickDaily(day)` picks five questions (easy, easy, medium, medium, hard),
  five different categories, at most two country answers, no question repeated for 100+ days (`tests/schedule.js`).
  `DAYS` holds each day's voyage leg; `PIN` pins the current day's set.
  The day turns over at each player's local midnight, so friends in different time zones can be a day apart for a few
  hours. Day N is the same puzzle for everyone, so boards compare by day number: each member entry carries the latest
  day played and the one before (`pday`, `ptoday`, `po`), and the viewer sees results for their own day number.
- **Scoring.** Every day is worth 100 leagues: questions are worth 10, 15, 20, 25, 30; a clue halves one question.
  Leagues add up across days into ships (Raft 0, Skiff 250, Cutter 750, Schooner 1600, Galleon 3000, Flagship 6000).
  Leagues never go down.
- **Grading** (`gradeWhy`): exact or listed alternative = right; small typos = right automatically; a bigger
  spelling slip or a listed near answer = "one more try" (once per question, the answer is never revealed);
  a different real place is wrong. Practice deck uses the same grader.
- **Endings.** 5/5 smooth sailing … 0/5 lost at sea; off-course endings wash up in a real nearby port (`endBase`).
- **Board invites** link to `/join/?crew=ID`, a small page (written by `build.py`) with its own preview picture that
  forwards into the game, so Messenger and others show the invite picture and fetch a fresh preview per board.
- **Coming back later.** A tab left open or a phone asleep past midnight starts the new day when it wakes (`dayCheck`);
  a started puzzle is kept until finished. Another tab's saved progress is picked up (`storage` event). On a shared
  device, progress belongs to the account it last synced with (`switchOwner`); someone else's is set aside on the device.
- **Saving.** localStorage (`meridian.v9.*`); signed-in players sync to Firestore `users/{uid}`.
  claude.ai players move to the own site with the "Continue on play-meridian.io" link (`#carry=`).

## Standing design rules (the owner's decisions; don't undo without asking)

- Name: Meridian. Score unit: **leagues** (never XP or points). No "№". No "+N" score graphics on reveals.
- Answers are always typed. Clues never give letter hints. Questions never repeat. Merciful grading.
- Every question has a clock (`TLIM`: 30, 30, 45, 45, 60 seconds). It starts once the question is on screen, keeps
  running if the player leaves or reloads (anti-cheat), and at zero whatever is typed is graded as the answer
  (otherwise "Time's up", a miss). The total time shows on the result screen only: not on boards or in shares.
- At most 2 country answers a day; five distinct categories a day.
- Most common English names (Río de la Plata, not River Plate).
- No emoji drawn in the UI (share text may use emoji). No white flag icon anywhere.
- No jumping-fish effect in the scenes. Every port is coastal.
- The map never shows while answering a question (it is a peek between questions and after the day).
- Dark theme only; navy base, with the day's sky colour as a soft aura.
- Fonts: Unbounded (wordmark only) and Bricolage Grotesque (everything else). Never a serif fallback.
- Brand mark: the title-screen compass (outer ring, faint inner ring, gold meridian line, slim needle pointing
  east-northeast at 70°, dark hub) with the tight gold MERIDIAN wordmark; same on the tab icon, app icons,
  header and link preview (`tools/brand/`).
- Map: flat land (title-globe green, sand deserts, white ice), crisp small islands, compass rose fixed top-right,
  no sea creatures (they dwarf the land). Port names never sit on the route, the ship or a dot.
- Privacy: no analytics or trackers. The privacy page must match what is actually stored.
- Anything that fades, rises or draws in must also be there with Reduce Motion on (iPhone setting) or when the phone
  skips animations: give it a `prefers-reduced-motion` rule (with `!important`) and check `tests/motion.py`.
- Keep both claude.ai artifacts public.

## Firebase

Project `meridian-a0692` (Spark/free plan). Web config is in `FBCFG` in the template; it is public by design and
the security rules protect the data. Sign-in is Google only, through `/__/auth/` on play-meridian.io (self-hosted
helper, see the workflow), so the account picker says play-meridian.io.
Authorized domains: play-meridian.io, www.play-meridian.io. OAuth redirect URI: `https://play-meridian.io/__/auth/handler`.
Firebase only runs on the own site (`OWN` is false on claude.ai and localhost).

Collections: `users/{uid}` (saved progress), `reports` (feedback, create-only), `crews/{id}`,
`crews/{id}/members/{uid}` and `crews/{id}/answers/{uid}_{day}` (friends boards; answers readable only by members who
finished that day), `stats/{day}` (anonymous count of finished voyages).
The admin inbox is `site/admin.html` (owner emails listed in `firestore.rules`).

Claude cannot open the Firebase console: when `firestore.rules` changes, give the owner the whole file to paste.
