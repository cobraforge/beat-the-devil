import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
MO = opt("mouth", 0.0); EY = opt("eye", 0.0); RES = opt("res", 0.018); SPP = opt("spp", 48); PX = opt("px", 1.6); PASS = opt("pass", "base"); NAME = opt("name", "devil"); PITCH = opt("pitch", 5.0); VT = opt("vt", "Standard")
S = scene(int(480*PX), int(400*PX), SPP); S.view_settings.view_transform = VT; S.view_settings.exposure = opt("exp", 0.0)
JAW = math.radians(25)*MO; HY, HZ = 0.10, -0.40            # the jaw turns about the x axis here
CJ, SJ = math.cos(JAW), math.sin(JAW)
def J(p): y, z = p[1]-HY, p[2]-HZ; return (p[0], CJ*y - SJ*z + HY, SJ*y + CJ*z + HZ) + tuple(p[3:])      # a jaw point, opened (front goes down)
def Ji(Q): y, z = Q[1]-HY, Q[2]-HZ; return (Q[0], CJ*y + SJ*z + HY, -SJ*y + CJ*z + HZ)                      # space, closed again
LU = [(0, -1.02, -0.62, .042), (0.20, -1.00, -0.60, .043), (0.38, -0.93, -0.525, .040), (0.56, -0.80, -0.515, .036), (0.72, -0.62, -0.565, .034), (0.82, -0.47, -0.62, .030)]
LL = [(0, -0.95, -0.93, .044), (0.22, -0.93, -0.92, .043), (0.44, -0.84, -0.875, .038), (0.62, -0.70, -0.79, .034), (0.75, -0.57, -0.70, .032), (0.82, -0.47, -0.62, .030)]
def low(i, p): w = [1, 1, .97, .86, .50, .0][i]; q = J(p); return tuple(a + (b - a)*w for a, b in zip(p, q))   # the lower lip goes with the jaw, less toward the corner
LLo = [low(i, p) for i, p in enumerate(LL)]
if MO > 0: k = MO; LU = [(x, y, z + 0.045*k*(1 - x/0.82), r) for x, y, z, r in LU]; c = (0.80, -0.46, -0.66 - 0.10*k, .040); LU[-1] = c; LLo[-1] = c
cu, cl = crom(LU, 80), crom(LLo, 80)
def slope(x): return 0.34*(x - 0.56)
def head(P):
    x, y, z = np.abs(P[0]), P[1], P[2]; Q = (x, y, z)
    d = ell(Q, (0, 0.42, 0.55), (0.96, 1.15, 0.98))                                   # cranium
    d = smin(d, ell(Q, (0, -0.22, 0.66), (0.66, 0.58, 0.46)), 0.26)                   # frontal bone
    d = smin(d, ell(Q, (0, -0.26, -0.52), (0.60, 0.62, 0.56)), 0.24)                  # maxilla
    d = smax(d, -ell(Q, (1.04, -0.36, 0.86), (0.20, 0.40, 0.24)), 0.22)               # the temple, sunk
    d = smin(d, tube(Q, [(0.42, -0.74, -0.27, .09), (0.70, -0.63, -0.21, .135), (0.96, -0.36, -0.06, .135), (1.10, 0.02, 0.06, .11), (1.10, 0.40, 0.10, .08)], 12), 0.11)      # cheekbones, high and hard
    # brow: a shelf of bone, driven down to the nose
    d = smin(d, tube(Q, [(0.0, -0.82, -0.01, .10), (0.17, -0.95, -0.035, .135), (0.38, -1.02, 0.075, .135), (0.60, -0.97, 0.215, .125), (0.80, -0.78, 0.335, .105), (0.95, -0.48, 0.45, .075), (1.02, -0.12, 0.56, .03)], 16), 0.09)
    d = smin(d, tube(Q, [(0.075, -0.87, 0.06, .045), (0.09, -0.83, 0.24, .055), (0.14, -0.735, 0.46, .040), (0.18, -0.62, 0.62, .02)], 10), 0.09)      # corrugator
    for a, b, c, r in ((.20, .33, .15, .040), (.24, .50, .15, .040), (.26, .66, .14, .036), (.26, .81, .13, .030)):                                     # the forehead's folds, bent up from the middle
        d = smin(d, tube(Q, [(a, -0.825 + 0.42*(b - .30), b, r*0.5), (a + .20, -0.755 + 0.45*(b - .30), b + c*0.62, r), (a + .44, -0.545 + 0.42*(b - .30), b + c, r*0.4)], 8), 0.13)
    # the eye: a deep socket, a ball, and lids that meet on a slant
    d = smax(d, -ell(Q, (0.56, -0.96, -0.02), (0.30, 0.42, 0.17), ((0.972, 0, 0.235), (0, 1, 0), (-0.235, 0, 0.972))), 0.09)
    ex, ey, ez = x - 0.56, y + 0.50, z + 0.02; ball = length(ex, ey, ez) - 0.245; hh = (0.030 + 0.085*EY)*np.sqrt(np.clip(1 - (ex/0.235)**2, 0, 1))
    lid = smax(ball, -(np.abs(ez - slope(x) - 0.012*EY) - hh), 0.03); d = smin(d, lid, 0.05)
    d = smin(d, tube(Q, [(0.30, -0.76, -0.10, .020), (0.42, -0.80, -0.155, .030), (0.60, -0.79, -0.165, .034), (0.80, -0.66, -0.09, .022)], 8), 0.05)     # under the eye
    d = smin(d, tube(Q, [(0.27, -0.80, -0.17, .016), (0.42, -0.80, -0.235, .026), (0.62, -0.75, -0.245, .022)], 8), 0.045)
    # nose: short and split, the wings flared by the snarl
    d = smin(d, tube(Q, [(0, -0.86, 0.02, .085), (0, -0.99, -0.12, .080), (0, -1.12, -0.29, .085), (0, -1.10, -0.37, .060)], 8), 0.09)
    d = smin(d, tube(Q, [(0.05, -1.08, -0.30, .055), (0.15, -1.03, -0.255, .070), (0.235, -0.92, -0.30, .060), (0.25, -0.86, -0.39, .035)], 8), 0.045)
    d = smax(d, -tube(Q, [(0.060, -1.18, -0.315, .020), (0.105, -1.10, -0.335, .044), (0.150, -0.98, -0.345, .046), (0.13, -0.82, -0.30, .03)], 8), 0.025)
    for i in range(3): d = smin(d, tube(Q, [(0.05, -0.97 - 0.03*i, 0.0 - 0.075*i, .014), (0.14, -0.93 - 0.02*i, -0.045 - 0.075*i, .024), (0.24, -0.83 - 0.01*i, -0.07 - 0.085*i, .012)], 6), 0.035)   # scrunched bridge
    # nose-to-jaw fold, and the hollow behind it
    d = smax(d, -ell(Q, (0.95, -0.50, -0.58), (0.20, 0.36, 0.34)), 0.18)
    d = smin(d, tube(Q, [(0.25, -0.93, -0.30, .040), (0.40, -0.90, -0.33, .062), (0.62, -0.75, -0.385, .066), (0.80, -0.54, -0.47, .050), (0.89, -0.38, -0.60 - 0.04*MO, .022)], 14), 0.085)
    d = smin(d, tube(Q, [(0.93, -0.44, -0.44, .025), (1.00, -0.26, -0.64, .040), J((0.96, -0.20, -0.88, .025))], 8), 0.05)
    d = smin(d, tube(Q, [(0, -0.93, -0.47, .115), (0.22, -0.90, -0.455, .11), (0.45, -0.78, -0.42, .10), (0.68, -0.58, -0.47, .08)], 10), 0.08)      # the flesh over the teeth
    # the jaw: a hard horseshoe running to a point
    K = Ji(Q)
    jw = tube(K, [(0, -0.92, -1.60, .125), (0.20, -0.84, -1.50, .135), (0.45, -0.60, -1.32, .125), (0.72, -0.22, -1.10, .125), (0.90, 0.10, -0.82, .12), (0.98, 0.20, -0.42, .11)], 14)
    jw = smin(jw, ell(K, (0, -0.94, -1.60), (0.17, 0.15, 0.17)), 0.10); jw = smin(jw, ell(K, (0, -0.42, -1.16), (0.52, 0.52, 0.30)), 0.16)
    jw = smin(jw, tube(K, [(0.0, -0.93, -1.22, .06), (0.20, -0.90, -1.20, .06), (0.42, -0.76, -1.10, .04)], 6), 0.12)
    jw = smin(jw, tube([(K[0], K[1], K[2])][0], [(0, -0.84, -1.05, .13), (0.26, -0.80, -1.04, .13), (0.50, -0.65, -1.00, .10), (0.70, -0.42, -0.94, .05), (0.80, -0.26, -0.90, .02)], 12), 0.17)
    d = smin(d, jw, 0.10); d = smin(d, tube(Q, [(0.90, -0.06, -0.10, .10), (0.93, -0.06, -0.50, .10), J((0.88, -0.06, -0.96, .07))], 8), 0.13)
    # the mouth, cut between the two lips
    zt, zb = np.interp(x, cu[:, 0], cu[:, 2]).astype(F), np.interp(x, cl[:, 0], cl[:, 2]).astype(F)
    cav = np.maximum(np.maximum(z - zt, zb - z)*0.75, x - 0.82); cav = np.maximum(cav, y - 0.15); d = smax(d, -cav, 0.035)
    d = smin(d, tube(Q, LU, 14), 0.040); d = smin(d, tube(Q, LLo, 14), 0.040)
    # ears, torn and pointed, laid back
    E = (Q[0], (Q[1] - 0.30)*2.2 + 0.30, Q[2]); er = tube(E, [(1.00, 0.30, -0.02, .14), (1.24, 0.30, 0.16, .15), (1.46, 0.34, 0.36, .10), (1.66, 0.40, 0.60, .012)], 10)*0.6
    er = smax(er, -tube(E, [(1.10, 0.02, 0.04, .07), (1.26, 0.06, 0.18, .09), (1.44, 0.10, 0.35, .05)], 8)*0.6, 0.04); d = smin(d, er, 0.05)
    # veins
    d = smin(d, tube(Q, [(0.93, -0.40, 0.56, .010), (0.84, -0.46, 0.72, .017), (0.78, -0.42, 0.92, .016), (0.62, -0.38, 1.08, .010)], 8), 0.03); d = smin(d, tube(Q, [(0.84, -0.46, 0.72, .012), (0.68, -0.58, 0.78, .014), (0.55, -0.56, 0.94, .008)], 6), 0.025)
    d = smin(d, ell(Q, (0.70, 0.04, 1.08), (0.36, 0.36, 0.22), ((0.8, 0, 0.6), (0, 1, 0), (-0.6, 0, 0.8))), 0.12)      # the horn's seat
    return d
def skin(co, no):
    x, y, z = np.abs(co[:, 0]) + 0.03*noise(co[:, 0]*3, co[:, 1]*3, co[:, 2]*3), co[:, 1], co[:, 2]
    wx, wz = x + 0.12*noise(x*3.1, y*3.1, z*3.1 + 7), z + 0.12*noise(x*2.7 + 4, y*2.7, z*2.7)
    calm = np.clip((np.hypot(x - 0.56, z) - 0.20)/0.12, 0.15, 1)                       # the lids stay clean
    lp = bump01(np.minimum(np.abs(z - np.interp(x, cu[:, 0], cu[:, 2])), np.abs(z - np.interp(x, cl[:, 0], cl[:, 2]))) - 0.03, 0.05)*(x < 0.86)*(y < -0.35)
    d = 0.016*fbm(x*4, y*4, z*4, 4) - 0.045*np.clip(ridged(wx*4.2, y*4.2, wz*5.6, 4) - 0.55, 0, 1) + 0.013*(ridged(wx*11, y*11, wz*11, 4) - 0.45) - 0.010*np.clip(ridged(wx*26, y*26, wz*26, 2) - 0.45, 0, 1)
    d -= 0.016*lp*np.clip(np.sin(x*70 + 3*noise(x*9, y*9, z*4)), 0, 1)
    return d*calm
hd = mesh("head", head, (-1.80, -1.40, -2.45), (1.80, 1.70, 1.62), RES, skin, sym=True)
eye = mesh("eye", lambda P: length(np.abs(P[0]) - 0.56, P[1] + 0.50, P[2] + 0.02) - 0.215, (-0.85, -0.85, -0.3), (0.85, -0.2, 0.3), 0.012)
# --- teeth: long, crooked, drawn from the bone
teeth = []; rg = np.random.default_rng(8)
def tooth(p, tip, r, bend=(0, -0.05, 0)):
    p, tip = np.array(p, float), np.array(tip, float); mid = (p + tip)/2 + np.array(bend)
    teeth.append(sweep("tooth", [(*p, r*0.96), (*(p*0.72 + mid*0.28), r), (*mid, r*0.74), (*(mid*0.4 + tip*0.6), r*0.40), (*tip, r*0.04)], 16, 14, lambda u, a: 1 + 0.06*np.sin(a*3 + u*2) + 0.03*np.sin(a*9)))
UP = [(0.065, .20, .046), (0.175, .24, .046), (0.305, .44, .062), (0.42, .25, .044), (0.52, .21, .040), (0.61, .17, .035), (0.69, .12, .030)]
LO = [(0.12, .17, .040), (0.235, .33, .052), (0.355, .20, .042), (0.46, .18, .038), (0.56, .15, .034), (0.65, .11, .028)]
for sg in (-1, 1):
    for tx, L, r in UP:
        q = cu[np.argmin(np.abs(cu[:, 0] - tx))]; L *= 0.86 + 0.28*rg.random(); lean = 0.03*(rg.random() - 0.5); tooth((sg*tx, q[1] + 0.085, q[2] + 0.07), (sg*(tx + lean), q[1] + 0.09, q[2] - 0.02 - L), r)
    cl0 = crom(LL, 80)
    for tx, L, r in LO:
        q = cl0[np.argmin(np.abs(cl0[:, 0] - tx))]; L *= 0.86 + 0.28*rg.random(); lean = 0.03*(rg.random() - 0.5)
        a, t, m = J((tx, q[1] + 0.10, q[2] - 0.08)), J((tx + lean, q[1] + 0.11, q[2] + 0.01 + L)), (0, -0.045, 0); tooth((sg*a[0], a[1], a[2]), (sg*t[0], t[1], t[2]), r, m)
def gums(P):
    Q = (np.abs(P[0]), P[1], P[2]); g = [(p[0]*0.96, p[1] + 0.115, p[2] + 0.015, .068) for p in LU]; h = [J((p[0]*0.96, p[1] + 0.125, p[2] - 0.03, .066)) for p in LL]; return np.minimum(tube(Q, g, 12), tube(Q, h, 12))
gm = mesh("gums", gums, (-0.95, -1.05, -2.1), (0.95, -0.1, -0.3), 0.014, lambda c, n: 0.012*fbm(c[:, 0]*9, c[:, 1]*9, c[:, 2]*9, 3))
tg = mesh("tongue", lambda P: tube(P, [J((0, 0.0, -1.0, .16)), J((0, -0.42, -0.96, .17)), J((0, -0.70, -0.99, .12)), J((0, -0.82, -1.03, .05))], 10), (-0.5, -1.1, -2.1), (0.5, 0.35, -0.6), 0.02, lambda c, n: 0.02*fbm(c[:, 0]*8, c[:, 1]*8, c[:, 2]*8, 3))
# --- horns, and the small spurs along the brow and jaw
HORN = [(0.56, 0.12, 0.96, .27), (0.92, 0.12, 1.30, .275), (1.40, 0.04, 1.36, .255), (1.80, -0.10, 1.00, .225), (1.94, -0.30, 0.44, .185), (1.80, -0.54, -0.04, .135), (1.54, -0.78, -0.22, .080), (1.32, -0.96, -0.12, .006)]
def ridge(U, A):
    k = U**0.86*27; f = k - np.floor(k); r = np.exp(-((f - 0.30)/0.20)**2); fade = np.clip(1.2 - U*1.3, 0, 1)
    return 1 + fade*(0.105*r*(0.75 + 0.25*np.cos(A)) - 0.03*np.sin(np.pi*f)) + 0.04*np.sin(A*7 + U*9)*(1 - U) + 0.05*np.cos(A*2 + 0.7)
hr = sweep("horn", HORN, 520, 88, ridge); horns = [hr, mirrored(hr)]
def spur(p, tip, r, bend):
    p, t = np.array(p, float), np.array(tip, float); m = (p + t)/2 + np.array(bend); o = sweep("spur", [(*p, r), (*m, r*0.62), (*t, r*0.03)], 40, 20, lambda u, a: 1 + 0.10*np.sin(u*44)*(1 - u) + 0.04*np.sin(a*5)); horns.extend([o, mirrored(o)])
spur((0.42, -1.00, 0.20), (0.47, -1.20, 0.40), .050, (0, -0.03, -0.03)); spur((0.62, -0.93, 0.33), (0.71, -1.10, 0.58), .058, (0, -0.03, -0.04)); spur((0.82, -0.72, 0.42), (0.96, -0.84, 0.64), .048, (0.02, -0.02, -0.04))
for p, t, r in (((0.95, -0.02, -0.92), (1.12, -0.10, -1.16), .055), ((0.76, -0.30, -1.12), (0.88, -0.42, -1.38), .055), ((0.50, -0.62, -1.36), (0.58, -0.78, -1.62), .055)): spur(J(p), J(t), r, (0.03, 0.0, -0.01))
o = sweep("chin", [(*J((0, -0.98, -1.66)), .075), (*J((0, -1.06, -1.80)), .050), (*J((0, -1.08, -1.98)), .003)], 40, 24, lambda u, a: 1 + 0.08*np.sin(u*40)*(1-u)); horns.append(o)
# --- paint: r = inflamed, g = soot, b = the cracks the fire shows through when he dies
def coat(co, no):
    x, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]; n = fbm(co[:, 0]*2.2, co[:, 1]*2.2, co[:, 2]*2.2 + 9, 4)
    eyeR = bump01(np.hypot((x - 0.56)/1.25, z + 0.03) - 0.16, 0.17); nose = bump01(np.hypot(x/1.2, z + 0.30) - 0.14, 0.14)*(y < -0.7)
    mth = bump01(np.minimum(np.abs(z - np.interp(x, cu[:, 0], cu[:, 2])), np.abs(z - np.interp(x, cl[:, 0], cl[:, 2]))) - 0.04, 0.12)*(x < 0.95)*(y < -0.2)
    ear = np.clip((x - 1.10)/0.25, 0, 1); red = np.clip(0.25 + 0.75*np.maximum.reduce([0.9*eyeR, nose, mth, 0.8*ear]) + 0.5*n, 0, 1)
    soot = np.clip(0.20 + 0.95*np.clip((z - 0.30)/0.9, 0, 1) + 0.5*np.clip((-1.25 - z)/0.5, 0, 1) + 0.8*n + 0.5*np.clip(no[:, 2], 0, 1), 0, 1)
    wx, wy, wz = co[:, 0] + 0.16*noise(co[:, 0]*3, co[:, 1]*3, co[:, 2]*3), co[:, 1] + 0.1*noise(co[:, 0]*3 + 5, co[:, 1]*3, co[:, 2]*3), co[:, 2] + 0.16*noise(co[:, 0]*3, co[:, 1]*3 + 8, co[:, 2]*3)
    ck = np.clip((ridged(wx*1.5, wy*1.5, wz*1.5, 5) - 0.70)/0.16, 0, 1); return red, soot, ck
paint(hd, "coat", coat)
# --- materials
mk = M("hide"); v = mk.coord(); n1 = mk.noise(v, 3.2, 8, .65, .6); n2 = mk.noise(v, 26, 8, .65); cr = mk.voro(v, 19); pt = mk.point(); _, red, soot, ck = mk.attr("coat")
base = mk.mix(red, (0.115, 0.010, 0.010), (0.46, 0.030, 0.016)); base = mk.mix(mk.math('MULTIPLY', soot, mk.ramp(n1, [(0.35, 0.35), (0.65, 1.0)])), base, (0.018, 0.0065, 0.0075))
base = mk.mix(1.0, base, mk.ramp(pt, [(0.41, 0.04), (0.49, 0.50), (0.56, 1.25)]), 'MULTIPLY')
mk.set(Base_Color=base, Roughness=mk.ramp(n2, [(0.30, 0.26), (0.70, 0.52)]), Specular_IOR_Level=0.7, Subsurface_Weight=0.08, Subsurface_Radius=(0.10, 0.02, 0.01), Subsurface_Scale=0.25)
bp = mk.bump(mk.ramp(cr, [(0.0, 0.0), (0.12, 1.0)]), 0.20, 0.010); bp = mk.bump(n2, 0.55, 0.020, bp); mk.set(Normal=bp); mk.on(hd)
me = M("eye"); me.set(Base_Color=(0.004, 0.001, 0.001), Roughness=0.12)
if opt("lit", 0): me.set(Emission_Color=(1.0, 0.16, 0.03), Emission_Strength=14.0)
me.on(eye)
mt = M("tooth"); vt = mt.coord(); mt.set(Base_Color=mt.ramp(mt.noise(vt, 9, 6), [(0.3, (0.22, 0.12, 0.05)), (0.7, (0.62, 0.48, 0.28))]), Roughness=0.24, Subsurface_Weight=0.2, Subsurface_Radius=(0.1, 0.05, 0.02), Subsurface_Scale=0.2); mt.on(*teeth)
mg = M("gum"); vg = mg.coord(); mg.set(Base_Color=mg.ramp(mg.noise(vg, 7), [(0.3, (0.04, 0.003, 0.005)), (0.7, (0.18, 0.015, 0.016))]), Roughness=0.18, Subsurface_Weight=0.2, Subsurface_Radius=(0.1, 0.02, 0.01), Subsurface_Scale=0.3); mg.on(gm, tg)
mh = M("horn"); vh = mh.coord(); nh = mh.noise(vh, 5, 8, .6, .5)
mh.set(Base_Color=mh.mix(1.0, mh.ramp(nh, [(0.3, (0.020, 0.012, 0.010)), (0.7, (0.13, 0.080, 0.055))]), mh.ramp(mh.point(), [(0.44, 0.12), (0.56, 1.0)]), 'MULTIPLY'), Roughness=0.36, Specular_IOR_Level=0.6, Normal=mh.bump(mh.noise(vh, 40, 4), 0.4, 0.01)); mh.on(*horns)
# --- light
from hide import pit_light, crack_pass
if PASS == "base": pit_light()
elif PASS == "maw":
    point((0, -0.42, J((0, 0, -0.90))[2]), 0.16, 34 + 26*MO, (1.0, 0.36, 0.08), "maw"); area((0, -0.62, -0.75 - 0.25*MO), (0, -3, -0.9 - 0.3*MO), 0.7, 5 + 12*MO, (1.0, 0.36, 0.08), "breath")
elif PASS == "cracks":
    crack_pass([hd])
camera(4.8, (0, -0.5), 14, PITCH, -0.6)
if opt("only", "") != "mesh": render(os.path.join(OUT, NAME + ".png"))
print("render eye at", project((0.56, -0.74, 0)), "mouth", project((0, -1.0, -0.78)))
