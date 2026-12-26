"""Kuker from the front, for the icon. Then run brand.py"""
import sys; A_ = sys.argv[1:]; sys.argv = ['x']
from six import *
os.makedirs(os.path.dirname(os.path.abspath(__file__)) + '/out', exist_ok=True); reset(); h, W = ALL['kuker'](0)
if not getattr(h, 'after', None): h.after = lambda q: None
pose(h, W, pitch=.12); H = h.pb('head').head
studio((-1, -2, 10), 1.15, az=-40)
for i, (az, el, w) in enumerate(((-50, 0, 6.6), (-28, -4, 6.6))):
    camera((H.x, H.y - .5, H.z + 1.55), az, el, w, 640, 640); shoot(os.path.dirname(os.path.abspath(__file__)) + f'/out/icon{i}.png', 24)
