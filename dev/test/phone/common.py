"""Shared by the phone tests: builds the game with a peephole (window.X), serves it here, opens it in Chrome as a phone.
Needs: pip install playwright pillow, and a Chrome or Chromium (CHROME=/path/to/chrome if it is not found)."""
import contextlib, functools, http.server, os, shutil, sys, tempfile, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); DEV = os.path.join(HERE, '..', '..'); ROOT = os.path.join(DEV, '..')
sys.path.insert(0, DEV)
import build
PEEP = ("window.X={G,SPOT,SURF,CLS,KIT,cam,plant,need,addF,shoot,ACD,bot,start,frame,"
        "n:()=>[FX.length,NUM.length,SAY.length,FEED.length,SHELL.length,G.B.length,G.O.length,G.ev.length],"
        "scr:()=>document.querySelector('.scr.on')?.id};"
        "Object.defineProperty(window.X,'NET',{get:()=>NET});Object.defineProperty(window.X,'TEAM',{get:()=>TEAM});")
OUT = os.environ.get('SHOTS', os.path.join(tempfile.gettempdir(), 'mayhem-shots')); os.makedirs(OUT, exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

@contextlib.contextmanager
def game():
    """gives (browser, address)"""
    d = tempfile.mkdtemp(); open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build.build(PEEP))
    for n in ('img', 'snd'): os.symlink(os.path.abspath(os.path.join(ROOT, n)), os.path.join(d, n))
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start()
    exe = os.environ.get('CHROME') or next((p for p in ('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser') if os.path.exists(p)), None)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=exe, args=['--no-sandbox', '--no-proxy-server', '--autoplay-policy=no-user-gesture-required', '--disable-features=WebRtcHideLocalIpsWithMdns'])
            yield b, 'http://127.0.0.1:%d/index.html' % s.server_port
            b.close()
    finally:
        s.shutdown(); shutil.rmtree(d, ignore_errors=True)

def phone(b, url, errors, w=844, h=390, scale=1, init=None):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=scale, has_touch=True, is_mobile=True)
    c.add_init_script(init or 'window.LINKTEST={relays:[],nortc:true}')   # never touch the real relays from a test
    g = c.new_page(); g.on('pageerror', lambda e: errors.append(str(e))); g.goto(url); g.wait_for_selector('#menu.on', timeout=30000)
    return g
