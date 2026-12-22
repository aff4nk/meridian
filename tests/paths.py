"""Where the tests find things. Everything is relative to the repo, so the tests run from any clone.
   CHROME: optional path to a Chrome binary (otherwise Playwright's own Chromium is used)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, 'build')
SITE = os.path.join(ROOT, 'site')
GAME = 'file://' + os.path.join(BUILD, 'game', 'index.html')
STUDIO = 'file://' + os.path.join(BUILD, 'studio', 'index.html')
GAMEJS = os.path.join(BUILD, 'game.js')
FONTS = os.path.join(ROOT, 'tests', 'node_modules', '@fontsource-variable')
OUT = os.path.join(ROOT, 'tests', 'out')
os.makedirs(OUT, exist_ok=True)
CHROME = os.environ.get('CHROME') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
def launch(p, **kw):
    args = ['--no-sandbox', '--allow-file-access-from-files']
    return p.chromium.launch(executable_path=CHROME, args=args, **kw) if CHROME else p.chromium.launch(args=args, **kw)
