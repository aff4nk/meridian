"""Build Meridian from source.

    python3 src/build.py

Reads  src/template.html (the whole game: markup, styles, script) and src/questions.js (the question bank),
writes
    site/index.html          the game for play-meridian.io (absolute preview tags)   <- committed, deployed by GitHub Pages
    build/game/index.html    the public claude.ai build                              <- published as an artifact
    build/studio/index.html  the owner build (Studio panel on)                       <- published as an artifact
    build/game.js            the game script alone, for the Node tests
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = 'play-meridian.io'


def p(*a):
    return os.path.join(ROOT, *a)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f:
        f.write(text)


S = open(p('src', 'template.html'), encoding='utf8').read()
Q = open(p('src', 'questions.js'), encoding='utf8').read()
assert S.count('/*QDATA*/') == 1, 'template needs exactly one /*QDATA*/ marker'
S = S.replace('/*QDATA*/', Q)
assert 'const STUDIO=false' in S

# claude.ai builds
write(p('build', 'game', 'index.html'), S)
T = S.replace('const STUDIO=false', 'const STUDIO=true').replace(
    '<title>Meridian · Daily Geography Bee</title>', '<title>Meridian Studio · owner build</title>')
write(p('build', 'studio', 'index.html'), T)

# the script alone, for Node tests
m = re.search(r'<script>(.*?)</script>', S, re.S) or re.search(r'<script[^>]*>(.*)</script>', S, re.S)
write(p('build', 'game.js'), m.group(1))

# own site: absolute preview tags so link previews work everywhere
base = 'https://' + DOMAIN
# The image URL carries a hash of the image, so apps that cached an old preview fetch the new one. No og:url or
# canonical: Facebook and Messenger would otherwise show the root page's cached preview for every invite link.
import hashlib
ogv = hashlib.md5(open(p('site', 'og.png'), 'rb').read()).hexdigest()[:8]
W = S.replace('<meta property="og:image" content="og.png">', f'<meta property="og:image" content="{base}/og.png?v={ogv}">')
write(p('site', 'index.html'), W)
write(p('site', 'CNAME'), DOMAIN + '\n')
print('built: site/index.html', os.path.getsize(p('site', 'index.html')), 'bytes; build/game, build/studio, build/game.js')
