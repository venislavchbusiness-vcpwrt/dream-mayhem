#!/usr/bin/env python3
"""Puts the pieces in dev/src together into the one page that phones open: index.html in the project's root.
   python3 dev/build.py          build the game
   python3 dev/build.py FILE     build somewhere else (used by the tests)"""
import base64, hashlib, json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://venislavchbusiness-vcpwrt.github.io/dream-mayhem/'
rd = lambda p: open(os.path.join(D, p), encoding='utf-8').read()

def face(name, weight, file):
    data = base64.b64encode(open(os.path.join(D, 'fonts', file), 'rb').read()).decode()
    return "@font-face{font-family:'%s';font-weight:%d;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}" % (name, weight, data)

def fill(text, mark, value):
    text, n = re.subn(mark, lambda _: value, text)
    assert n == 1, (mark, n)
    return text

def build(dev=''):
    # changes by itself when the icon or the link picture changes, so phones and chats fetch the new one
    pic = hashlib.sha1(b''.join(open(os.path.join(D, '..', f), 'rb').read() for f in ('card.jpg', 'icon.png'))).hexdigest()[:4]
    page = rd('src/page.html').replace('{{BASE}}', BASE).replace('{{PIC}}', pic)
    page = fill(page, r'/\*FONTS\*/', face('Russo One', 400, 'russo-one-latin-400-normal.woff2')
                + face('Saira Condensed', 500, 'saira-condensed-latin-500-normal.woff2')
                + face('Saira Condensed', 700, 'saira-condensed-latin-700-normal.woff2'))
    art = fill(rd('src/art.js'), r'/\*ATLAS\*/\s*\{\}', json.dumps(json.loads(rd('art/atlas.json')), separators=(',', ':')))
    game = fill(rd('src/game.js'), r'/\*SOUNDS\*/\s*\{\}', json.dumps(json.loads(rd('sound/offsets.json'))))
    game = fill(game, r'/\*DEV\*/', dev)
    return (page + '<script>\n' + rd('src/link.js').replace('{{PIC}}', pic) + '</script>\n<script>\n{\n' + rd('src/rules.js') + art + game
            + '}\n</script></body></html>\n')

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '..', 'index.html')
    s = build()
    open(out, 'w', encoding='utf-8').write(s)
    print('built', os.path.relpath(out), round(len(s) / 1000), 'KB')
