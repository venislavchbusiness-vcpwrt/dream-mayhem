"""repaints the texture sheets: platinum scalp, white outfit, blue stone"""
from PIL import Image; import numpy as np, cv2
S = os.path.dirname(os.path.abspath(__file__)) + '/rb/p1/'; O = os.path.dirname(os.path.abspath(__file__)) + '/rb/p2/'; import os; os.makedirs(O, exist_ok=True)
K = 2048 / 859.
FACE = [(1175, 84), (1250, 80), (1330, 80), (1395, 105), (1440, 155), (1482, 210), (1494, 300), (1562, 322), (1570, 380), (1605, 420), (1717, 440), (1717, 545), (1520, 602), (1390, 692), (1290, 712), (1200, 672), (1060, 592), (985, 532), (859, 502), (859, 440), (990, 410), (1018, 385), (1028, 260), (1058, 225), (1095, 210), (1130, 150)]
FP = np.array([((x - 859) * K, y * K) for x, y in FACE], np.int32)
if __name__ == '__main__':
    rd = lambda n: cv2.cvtColor(np.array(Image.open(S + n).convert('RGB')), cv2.COLOR_RGB2BGR)
    h = rd('f010_head_color.tga'); m = np.zeros(h.shape[:2], np.uint8); cv2.fillPoly(m, [FP], 255); hs = cv2.cvtColor(h, cv2.COLOR_BGR2HSV); hair = (m == 0) & (hs[..., 0] > 8) & (hs[..., 0] < 32); hair[int(530 * K):, :int(286 * K)] = 0; g = cv2.cvtColor(h, cv2.COLOR_BGR2GRAY).astype(np.float32); pl = np.clip((g / 255) ** .9 * .80, 0, 1)[..., None] * np.array((205, 226, 238.)); h = np.where(hair[..., None], pl, h).astype(np.uint8)
    top = np.zeros_like(m); cv2.fillPoly(top, [np.array([(1150, 60), (1420, 60), (1420, 112), (1290, 122), (1150, 128)], np.float32).__sub__((859, 0)).__mul__(K).astype(np.int32)], 255); top = cv2.GaussianBlur(top, (0, 0), 14)[..., None] / 255.; h = (h * (1 - top) + (pl * .25 + np.array((120, 158, 178.)) * .75) * top).astype(np.uint8)
    hs = cv2.cvtColor(h, cv2.COLOR_BGR2HSV); y0, y1, x0, x1 = [int(v * K) for v in (615, 672, 400, 450)]; r = hs[y0:y1, x0:x1]; red = ((r[..., 0] < 8) | (r[..., 0] > 172)) & (r[..., 1] > 110); r[..., 0][red] = 104; hs[y0:y1, x0:x1] = r; h = cv2.cvtColor(hs, cv2.COLOR_HSV2BGR); raw = h.copy()
    paint = lambda i, n=4, a=46, b=13: paint(cv2.bilateralFilter(i, 0, a, b), n - 1, a, b) if n else i
    h = paint(h); keep = np.zeros(h.shape[:2], np.uint8)
    for ex in (1231, 1348): cv2.ellipse(keep, (int((ex - 859) * K), int(238 * K)), (int(36 * K), int(26 * K)), 0, 0, 360, 255, -1)
    for ex, q in ((1234, -8), (1347, 8)): cv2.ellipse(keep, (int((ex - 859) * K), int(212 * K)), (int(44 * K), int(13 * K)), q, 0, 360, 255, -1)
    keep = cv2.GaussianBlur(keep, (0, 0), 12)[..., None] / 255.; crisp = np.clip(cv2.addWeighted(raw, 1.7, cv2.GaussianBlur(raw, (0, 0), 22), -.7, 0), 0, 255); h = (h * (1 - keep) + crisp * keep).astype(np.uint8)
    f = h.astype(np.float32); blob = lambda x, y, a, b, s_: cv2.GaussianBlur(cv2.ellipse(np.zeros(h.shape[:2], np.float32), (int((x - 859) * K), int(y * K)), (int(a * K), int(b * K)), 0, 0, 360, 1, -1), (0, 0), s_)[..., None]
    lip = blob(1287, 349, 40, 14, 9); f = f * (1 - .58 * lip) + np.array((88, 66, 205.)) * .58 * lip
    for cx in (1188, 1384): ch = blob(cx, 318, 34, 24, 40); f = f * (1 - .20 * ch) + np.array((118, 122, 232.)) * .20 * ch
    for ex in (1231, 1348): li = blob(ex, 232, 34, 13, 12); f = f * (1 - .20 * li) + np.array((70, 74, 110.)) * .20 * li
    ey, ex_ = np.mgrid[0:2048, 0:2048]; rr = np.hypot(ex_ - (1085 - 859) * K, ey - 800 * K); ir = np.clip((17 * K - rr) / 8, 0, 1)[..., None] * np.clip((rr - 6 * K) / 5, 0, 1)[..., None]; f = f * (1 - .55 * ir) + np.clip(f * np.array((1.9, 1.35, .75)), 0, 255) * .55 * ir; cv2.imwrite(O + 'head_color.png', np.clip(f, 0, 255).astype(np.uint8))
    b = rd('f010_body_color.tga'); a, c, d, e = [int(v * K) for v in (622, 658, 478, 522)]; reg = b[a:c, d:e]; mk = (cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY) > cv2.GaussianBlur(cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY), (0, 0), 9) + 6).astype(np.uint8) * 255; b[a:c, d:e] = cv2.inpaint(reg, cv2.dilate(mk, np.ones((5, 5))), 5, cv2.INPAINT_TELEA)
    sk = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); sk = cv2.GaussianBlur(((sk[..., 0] < 22) & (sk[..., 1] > 45)).astype(np.float32), (0, 0), 4)[..., None]; b = (paint(b) * sk + cv2.addWeighted(paint(b, 2, 30, 7), 1.35, cv2.GaussianBlur(b, (0, 0), 24), -.35, 0) * (1 - sk)).astype(np.uint8); hs = cv2.cvtColor(b, cv2.COLOR_BGR2HSV).astype(np.float32); teal = (hs[..., 0] > 82) & (hs[..., 0] < 108) & (hs[..., 1] > 60); hs[..., 1][teal] *= .05; hs[..., 2][teal] = np.clip(hs[..., 2][teal] * .55 + 125, 0, 255); wh = (hs[..., 1] < 34) & (hs[..., 2] > 60); hs[..., 2][wh] = np.clip(255 * (hs[..., 2][wh] / 255) ** .55 * 1.03, 0, 250); hs[..., 1][wh] = 6; hs[..., 0][wh] = 18
    cv2.imwrite(O + 'body_color.png', cv2.cvtColor(hs.astype(np.uint8), cv2.COLOR_HSV2BGR))
