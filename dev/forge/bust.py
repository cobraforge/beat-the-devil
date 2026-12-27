import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *; from hide import *
"""his neck and shoulders, coming up out of the dark: 640 x 340 px, the eye line 60 px above the top edge's middle"""
RES = opt("res", 0.03); SPP = opt("spp", 48); PX = opt("px", 1.5); NAME = opt("name", "bust")
S = scene(int(640*PX), int(360*PX), SPP); S.view_settings.view_transform = "Standard"
def bust(P):
    x, y, z = np.abs(P[0]), P[1], P[2]; Q = (x, y, z)
    d = tube(Q, [(0, 0.45, -0.7, .60), (0, 0.55, -1.4, .62), (0, 0.65, -2.1, .85)], 8)
    d = smin(d, tube(Q, [(0.45, 0.70, -0.8, .34), (0.95, 0.72, -1.28, .40), (1.65, 0.72, -1.62, .40), (2.3, 0.70, -1.85, .36)], 10), 0.22)          # trapezius
    d = smin(d, tube(Q, [(0.72, 0.18, -0.85, .10), (0.48, -0.10, -1.35, .145), (0.24, -0.16, -1.78, .115), (0.12, -0.16, -1.95, .06)], 10), 0.08)       # the cord of the neck
    d = smin(d, tube(Q, [(0.30, 0.02, -1.1, .05), (0.16, -0.06, -1.5, .07), (0.07, -0.08, -1.86, .04)], 8), 0.07)
    d = smin(d, tube(Q, [(0.08, -0.20, -1.98, .13), (0.60, -0.26, -1.94, .125), (1.20, -0.06, -1.80, .13), (1.85, 0.24, -1.72, .15), (2.2, 0.42, -1.74, .12)], 12), 0.16)   # collarbone
    d = smin(d, ell(Q, (2.45, 0.55, -2.28), (.66, .62, .72)), 0.16); d = smin(d, ell(Q, (2.05, 0.20, -2.42), (.36, .44, .60)), 0.10)                  # shoulder, in its heads
    d = smin(d, ell(Q, (0.98, -0.02, -2.50), (1.02, 0.46, 0.55), ((0.97, 0, 0.22), (0, 1, 0), (-0.22, 0, 0.97))), 0.20)                                # chest
    d = smin(d, ell(Q, (0, 0.85, -3.1), (1.75, .85, 1.6)), 0.22); d = smin(d, tube(Q, [(2.45, 0.5, -2.3, .55), (2.95, 0.5, -3.2, .52), (3.3, 0.4, -4.4, .46)], 8), 0.16); d = smax(d, -tube(Q, [(0, -0.62, -2.2, .06), (0, -0.60, -2.8, .09), (0, -0.55, -3.6, .06)], 6), 0.16)
    for pts in ([(0.62, 0.10, -1.05, .016), (0.70, -0.02, -1.45, .026), (0.95, -0.14, -1.72, .022), (1.4, -0.12, -1.92, .02), (1.8, 0.02, -2.2, .016)], [(0.95, -0.14, -1.72, .016), (1.05, -0.38, -2.15, .02), (1.35, -0.42, -2.5, .014)], [(2.0, -0.18, -2.0, .015), (2.2, -0.16, -2.4, .02), (2.1, -0.18, -2.9, .02)]):
        d = smin(d, tube(Q, pts, 12), 0.035)
    return d
def skin(co, no):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]; wx, wz = x + 0.12*noise(x*2.1, y*2.1, z*2.1 + 7), z + 0.12*noise(x*2 + 4, y*2, z*2)
    return 0.020*fbm(x*3, y*3, z*3, 4) - 0.045*np.clip(ridged(wx*2.6, y*2.6, wz*3.6, 4) - 0.56, 0, 1) + 0.016*(ridged(wx*8, y*8, wz*8, 4) - 0.45) - 0.009*np.clip(ridged(wx*20, y*20, wz*20, 2) - 0.45, 0, 1)
bd = mesh("bust", bust, (-3.6, -1.3, -4.6), (3.6, 1.9, -0.4), RES, skin, sym=True, slack=2.4)
def coat(co, no):
    n = fbm(co[:, 0]*1.5, co[:, 1]*1.5, co[:, 2]*1.5 + 3, 4); return np.clip(0.28 + 0.6*n, 0, 1), np.clip(0.42 + 0.9*n + 0.45*np.clip(no[:, 2], 0, 1), 0, 1), cracks(co*0.8)
paint(bd, "coat", coat); hide_material().on(bd); sp = []
for p, t, r in (((1.15, 0.62, -1.02), (1.30, 0.66, -0.52), .10), ((1.62, 0.62, -1.25), (1.86, 0.62, -0.74), .12), ((2.12, 0.55, -1.42), (2.46, 0.52, -0.92), .12), ((2.60, 0.45, -1.62), (3.04, 0.40, -1.24), .11)):
    a, b = np.array(p), np.array(t); m = (a + b)/2 + np.array([0.05, -0.03, -0.03]); o = sweep("spur", [(*a, r), (*m, r*0.62), (*b, r*0.02)], 40, 24, lambda u, A: 1 + 0.10*np.sin(u*46)*(1 - u) + 0.04*np.sin(A*5)); sp += [o, mirrored(o)]
horn_material().on(*sp)
if opt("pass", "base") == "cracks": crack_pass([bd], 1.6)
else: pit_light(1.15, -1.6)
if opt("pass", "base") == "base": area((0, -3.4, 2.0), (0, 0, -2), 1.6, 26, (0.55, 0.42, 0.70), "cold2")
camera(6.4, (0, -2.4), 14, 5, -0.6)
if opt("pass", "base") == "base": area((0, -2.0, -5.0), (0, 0, -3), 2.0, 60, (1.0, 0.25, 0.07), "low")
render(os.path.join(OUT, NAME + ".png"))
