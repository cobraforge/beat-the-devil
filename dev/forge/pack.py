"""turns the renders and simulations in out/ into the game's sprites in art/. pack.py <group...>"""
import sys, os, numpy as np, cv2
from PIL import Image
from flame import crisp, lut, load
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"); ART = os.environ.get("BTD_ART", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art")); os.makedirs(ART, exist_ok=True)
def rd(n):
    im = cv2.imread(os.path.join(D, n + ".png"), -1).astype(np.float32)/65535.0; im = im[..., [2, 1, 0, 3]] if im.shape[2] == 4 else im[..., ::-1]; return im
def grade(im, gain=1.0, gamma=1.0, sat=1.0, black=0.0):
    c = np.clip((im[..., :3] - black)/(1 - black), 0, None)*gain; c = np.clip(c, 0, 1)**gamma; l = c @ np.array([.3, .59, .11], np.float32); c = np.clip(l[..., None] + (c - l[..., None])*sat, 0, 1); o = im.copy(); o[..., :3] = c; return o
def rs(im, w, h): return np.clip(cv2.resize(im, (int(w), int(h)), interpolation=cv2.INTER_AREA if w <= im.shape[1] else cv2.INTER_CUBIC), 0, 1)
def pre(im): o = im.copy(); o[..., :3] *= o[..., 3:]; return o
def unpre(im): o = im.copy(); o[..., :3] = np.where(o[..., 3:] > 1e-4, o[..., :3]/np.maximum(o[..., 3:], 1e-4), 0); return np.clip(o, 0, 1)
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor(6); JOBS = []
def save(name, im, q=84, aq=90): JOBS.append(POOL.submit(_save, name, im, q, aq))
def _save(name, im, q, aq):
    im = (np.clip(im, 0, 1)*255 + 0.5).astype(np.uint8); p = os.path.join(ART, name + ".webp"); Image.fromarray(im).save(p, "WEBP", quality=q, alpha_quality=aq, method=6, exact=False); print("%-10s %4dx%-4d %4d KB" % (name, im.shape[1], im.shape[0], os.path.getsize(p)//1024))
def atlas(cells, cols):
    h, w = cells[0].shape[:2]; rows = -(-len(cells)//cols); A = np.zeros((rows*h, cols*w, cells[0].shape[2]), np.float32)
    for i, c in enumerate(cells): A[i//cols*h:(i//cols+1)*h, i % cols*w:(i % cols+1)*w] = c
    return A
def light(im): return im[..., :3]*im[..., 3:]                                 # an additive layer: colour already times its cover, on black
def ramp(n, a, b, o0=0.0, o1=1.0): return np.interp(np.arange(n), [a, b], [o0, o1]).astype(np.float32)

DG = (1.02, 1.24, 1.0)
def devil():
    P = 2.5; f = [grade(rd("F_devil%d" % i), *DG) for i in range(7)]; H, W = f[0].shape[:2]
    jx0, jx1, jy0, jy1 = [int(v*P) for v in (104, 376, 158, 400)]; fe = int(14*P)      # the part of the frame the jaw moves
    top = pre(f[0]); m = np.ones((H, W), np.float32); m[jy0 + fe:, jx0:jx1] = 0; m[jy0:jy0+fe, jx0:jx1] = 1 - ramp(fe, 0, fe-1)[:, None]*0; horn = np.ones(W, np.float32)
    save("devil", unpre(top*m[..., None])[:int(300*P)])
    cells = []
    for i in range(7): c = pre(f[i])[jy0:jy1, jx0:jx1].copy(); a = np.ones(jy1 - jy0, np.float32); a[:fe] = ramp(fe, 0, fe - 1) if i else 1.0; cells.append(unpre(c*a[:, None, None]))
    save("jaw", atlas(cells, 4)); Q = 1.25; q = [int(v*Q) for v in (104, 376, 158, 400)]
    save("maw", atlas([light(rd("F_maw%d" % i))[q[2]:q[3], q[0]:q[1]] for i in range(7)], 4), 82)
    e = pre(grade(rd("F_eye"), *DG)); ex, ey, r = 296.4, 143.4, (46, 34); cl = []
    for sx in (-1, 1):
        x0, y0 = int((240 + sx*56.4 - r[0])*P), int((ey - r[1])*P); c = e[y0:y0+int(2*r[1]*P), x0:x0+int(2*r[0]*P)]; yy, xx = np.mgrid[-1:1:c.shape[0]*1j, -1:1:c.shape[1]*1j]; k = np.clip((1 - np.hypot(xx, yy))/0.22, 0, 1).astype(np.float32); cl.append(unpre(c*k[..., None]))
    save("eyes", atlas(cl, 2)); save("devilburn", light(rd("F_dcrack")), 80)
    b = grade(rd("F_bust"), 0.80, 1.15, 1.05); h = b.shape[0]; fade = np.clip(np.interp(np.arange(h)/2.0, [0, 130, 300], [1, 1, 0]), 0, 1).astype(np.float32)**1.3; b[..., 3] *= fade[:, None]; b[..., :3] *= np.interp(np.arange(h)/2.0, [0, 60, 200], [1, 0.85, .35]).astype(np.float32)[:, None, None]; save("bust", b[:int(300*2)], 80)
    c = light(rd("F_bcrack")); c *= np.clip(np.interp(np.arange(c.shape[0]), [0, 130, 300], [1, 1, 0]), 0, 1).astype(np.float32)[:, None, None]; save("bustburn", c[:300], 78)
def hand():
    G = dict(gain=0.92, gamma=1.12, sat=1.08); P, Q = 2.2, 1.1; save("hand", atlas([grade(rd("F_hand%d" % i), **G) for i in range(16)], 4)); save("handfire", atlas([light(rd("F_hfire%d" % i)) for i in range(16)], 4), 78)
    a = grade(rd("F_arm"), **G); n = int(372*P); f = int(12*P); k = np.ones(n, np.float32); k[-f:] = 1 - ramp(f, 0, f - 1); save("arm", unpre(pre(a)[:, :n]*k[None, :, None])[int(30*P):int(190*P)])
    cut = lambda im: im[int(30*Q):int(190*Q), :int(372*Q)]
    save("armfire", cut(light(rd("F_afire"))), 78); save("handburn", light(rd("F_hcrack")), 80); save("armburn", cut(light(rd("F_acrack"))), 80)
def cap(im, knee, top):                                                      # highlights rolled off above the knee: the lake must stay dimmer than fire
    c = im[..., :3]; l = c.max(-1, keepdims=True); k = np.where(l > knee, knee + (top - knee)*(1 - np.exp(-(l - knee)/(top - knee))), l); o = im.copy(); o[..., :3] = c*k/np.maximum(l, 1e-5); return o
def hdr(n, stops=2.5):                                                        # a backdrop rendered dark, to keep its highlights: back to full light, in linear
    c = rd(n)[..., :3]; l = np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)*2**stops; return l.astype(np.float32)
def srgb(l): return np.where(l <= .0031308, l*12.92, 1.055*np.maximum(l, 1e-8)**(1/2.4) - .055).astype(np.float32)
def embers(l, top):                                                           # molten rock by its heat: deep red, orange, then a pale core, never as bright as fire
    m = l.max(-1, keepdims=True); k = np.clip((m - .10)/.22, 0, 1); t = np.clip(np.log2(np.maximum(m, 1e-4)/.10)/5.2, 0, 1); P = np.array([[.20, .010, .002], [.55, .055, .008], [.92, .17, .018], [1.0, .29, .030], [1.0, .50, .11]], np.float32); x = np.linspace(0, 1, 5)
    hot = np.concatenate([np.interp(t, x, P[:, i]) for i in range(3)], -1).astype(np.float32)*np.interp(t, [0, .5, 1], [.45, .85, 1.0]).astype(np.float32)*top; return l*(1 - k) + hot*k
def warm(im, top=.66):                                                         # fire in stone: brightness kept, hue run along embers, deep red to orange
    l = im.max(-1, keepdims=True); t = np.clip((l - .16)/(top - .16), 0, 1); hue = np.array([1, .13, .015])*(1 - t) + np.array([1, .47, .10])*t; k = np.clip((l - .13)/.12, 0, 1); return (im*(1 - k) + l*hue*k).astype(np.float32)
def pit():
    f = hdr("F_pfar"); h = f.shape[0]; v = np.interp(np.arange(h)/h, [0, .30, .55, .74, 1], [.85, .80, .86, 1.0, 1.0]).astype(np.float32)[:, None, None]; f = grade(srgb(np.clip(embers(f, .62), 0, 1)), 0.86, 1.18)*v; save("pit", f, 93)
    save("pitnear", grade(rd("F_pnear"), 0.75, 1.15), 86)
    g = [grade(srgb(np.clip(embers(hdr("F_pglow" + q), .50), 0, 1)), 0.62, 1.25, 1.0, 0.15) for q in "AB"]; save("pitglow", np.concatenate(g, 1), 88)
def loop(a, n, x):                                                            # the last x frames dissolve into the first
    o = a[:n].copy()
    for i in range(x): w = (i + 0.5)/x; o[i] = a[i]*w + a[n+i]*(1-w)
    return o
def edge(I, l, r, t, b, s=3):
    h, w = I.shape[1:]; k = np.ones((h, w), np.float32)
    if l: k[:, :l] = 0; k[:, l:l+s] *= ramp(s, 0, s-1)
    if r: k[:, w-r:] = 0; k[:, w-r-s:w-r] *= 1 - ramp(s, 0, s-1)
    if t: k[:t] = 0
    if b: k[h-b:] = 0
    return I*k
def flame():
    c = load("columnF"); print("column", c.shape); c = edge(c, 2, 2, 2, 0); h = c.shape[1]; c = c[:, :h - int(h*0.030)]; c = loop(c, 36, 10); K = .12
    save("flame", atlas([rs(lut(crisp(x, K)), 144, 384) for x in c], 9), 76)
def lick():                                                                   # a flame with no floor under it: the column's upper part, drawn in to nothing at its root
    c = loop(edge(load("columnF"), 2, 2, 2, 0), 36, 10)[:, 40:200]; h, w = c.shape[1:]; v = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None]; r = np.interp(v, [0, .72, 1], [1.2, .62, .10]); k = np.clip((r - np.abs(x))/.22, 0, 1)*np.interp(v, [0, .74, 1], [1, 1, 0]); save("lick", atlas([rs(lut(crisp(y*k.astype(np.float32), .14)), 88, 160) for y in c[::2]], 9), 78)
def breath():
    b = edge(load("breathF"), 3, 3, 0, 0, 5); print("breath", b.shape); b = b[:, :b.shape[1] - 3]; sel = np.round(np.linspace(6, 45, 30)).astype(int); save("breath", atlas([rs(lut(crisp(b[i], .105)), 252, 420) for i in sel], 6), 76)
def jet():
    j = edge(load("jetF"), 0, 3, 3, 3, 13); print("jet", j.shape); j = loop(j, 16, 10); save("jet", atlas([rs(lut(crisp(x, .12)), 480, 120) for x in j], 4), 76)
def blast():
    s = load("blastF"); print("blast", s.shape); save("blast", atlas([rs(lut(crisp(s[i], .10)), 160, 160) for i in range(20)], 5), 76)
def l2():
    d = hdr("F_dungeon"); h = d.shape[0]; v = np.interp(np.arange(h)/h, [0, .3, .6, .8, 1], [.78, .66, .64, .85, .9]).astype(np.float32)[:, None, None]; fl = np.interp(np.arange(h)/h, [0, .86, .94, 1], [1, 1, 2.1, 2.4]).astype(np.float32)[:, None, None]; d = srgb(np.clip(embers(d*.62*fl, .50), 0, 1))
    save("dungeon", grade(d, 0.95, 1.22)*v, 92); save("dungeonglow", rs(grade(d, 0.60, 1.35, 1.1, 0.12)*v, 460, 680), 88)
    M = dict(gain=0.92, gamma=1.18, sat=0.92)
    for n, o in dict(back="w_back", front="w_front", upper="w_upper", fore="w_fore", fist="w_fist", lamp="w_lamp", shutter="w_shutter", ball="w_ball", kbody="k_body", khelm="k_helm", kthigh="k_thigh", kshin="k_shin", kboot="k_boot", trident="k_trident", xbow="k_xbow", cage="cage").items():
        im = grade(rd("F_a_" + n), **M)
        if n == "back":
            f = np.interp(np.arange(im.shape[0])/im.shape[0], [0, .70, .97], [1, 1, .0]).astype(np.float32); im[..., 3] *= f[:, None]
            u = np.arange(im.shape[0])/250.0 - 1.5; xx = np.abs(np.arange(im.shape[1])/250.0 - 1.5); k = np.interp(u, [.70, 1.30], [1, .10]).astype(np.float32)[:, None]; body = (xx[None, :] < .62).astype(np.float32); body = cv2.GaussianBlur(np.repeat(body, im.shape[0], 0), (0, 0), 10)      # his skirts of plate go down into the dark; the cloak round them does not
            im[..., :3] *= (1 - body*(1 - k))[..., None]
        save(o, im, 86)
    save("w_helm", grade(rd("F_a_helm"), **M), 86); save("w_pauldron", grade(rd("F_a_pauldron"), **M), 86); save("heart", grade(rd("F_heart"), 1.0, 1.45, 1.12), 90)
    save("fork", grade(rd("F_a_fork"), 1.1, 1.0, 1.1), 88); save("g_frame", grade(rd("F_gate_frame"), 1.0, 1.05), 88); save("g_leaf", grade(rd("F_gate_leaf"), 1.05, 1.0, 1.05), 88); c = pre(grade(rd("F_gate_clouds"), 0.95, 1.0)); c = cv2.GaussianBlur(c, (0, 0), 7)*.8 + cv2.GaussianBlur(c, (0, 0), 2.5)*.2; hh, ww = c.shape[:2]; yy, xx = np.mgrid[-1:1:hh*1j, -1:1:ww*1j]; e = np.clip(1.25*(1 - np.abs(xx)**2.2), 0, 1)*np.clip((1 - yy)*2.2, 0, 1); save("g_clouds", unpre(c*e[..., None].astype(np.float32)*.92), 84)
    p = grade(rd("F_point"), 0.92, 1.12, 1.08); p[..., 3] *= np.interp(np.arange(p.shape[0])/p.shape[0], [0, .72, .93], [1, 1, 0]).astype(np.float32)[:, None]; save("point", p, 86)
if __name__ == "__main__":
    for g in sys.argv[1:]: globals()[g]()
    for j in JOBS: j.result()
