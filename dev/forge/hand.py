import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *; from hide import *
C = opt("curl", 0.3); RES = opt("res", 0.014); SPP = opt("spp", 48); PX = opt("px", 3.0); PASS = opt("pass", "base"); NAME = opt("name", "hand"); POINT = opt("point", 0); ROLL = math.radians(opt("roll", 48.0)); FULL = opt("full", 0)
X0, X1, Z0, Z1 = (-4.9, 1.5, -1.25, 1.15) if FULL else (-1.3, 1.5, -1.25, 1.15)
S = scene(int((X1-X0)*100*PX), int((Z1-Z0)*100*PX), SPP); S.view_settings.view_transform = "Standard"
rad = math.radians; mix = lambda a, b: a + (b-a)*C
# local frame of the hand: f forward along the reach, u toward the thumb, p out of the palm. Rolled so the back faces up and at you.
f = np.array([1, 0, 0.0]); cr, sr = math.cos(ROLL), math.sin(ROLL); u = np.array([0, sr, cr]); p = np.array([0, cr, -sr])      # the arm at the picture's left is his right: thumb up and on the far side, palm down and away
tilt = rad(-14); ct, st = math.cos(tilt), math.sin(tilt); Rt = np.array([[ct, 0, -st], [0, 1, 0], [st, 0, ct]])        # the wrist drops a little
f, u, p = Rt@f, Rt@u, Rt@p
W = np.array([-0.52, 0.02, 0.05])                            # the wrist
AX = np.eye(3)                                               # the forearm's own axes, as rows: along it, away from the back, toward the thumb
if POINT:                                                    # straight out at you, palm down, the arm falling away behind to the lower right
    f = np.array([-0.10, -0.99, 0.04]); f /= np.linalg.norm(f); u = np.array([-0.94, 0.10, 0.18]); u -= f*np.dot(f, u); u /= np.linalg.norm(u); p = np.cross(f, u); p = p if p[2] < 0 else -p
    W = np.array([0.46, 0.75, -0.10]); ax = np.array([-0.36, -0.60, 0.72]); ax /= np.linalg.norm(ax); ay = p - ax*np.dot(ax, p); ay /= np.linalg.norm(ay); AX = np.stack([ax, ay, u - ax*np.dot(ax, u) - ay*np.dot(ay, u)])
def B(q): return np.asarray(q, float)@AX
def at(a, b, c): return W + f*a + u*b + p*c
chains = []                                                  # fingers: joint positions and radii
def finger(base, fan, lens, flex, radii, talon, hook, d0=f, up=p, side=u):
    pt = np.array(base, float); a = rad(fan); d = d0*math.cos(a) + side*math.sin(a); b = up; P = [pt]; ang = 0
    for L, fl in zip(lens, flex): ang += rad(fl); v = d*math.cos(ang) + b*math.sin(ang); pt = pt + v*L; P.append(pt)
    t = [P[-1]]
    for i in range(5): ang += rad(hook/5); v = d*math.cos(ang) + b*math.sin(ang); t.append(t[-1] + v*talon/5)
    chains.append((P, radii, t)); return P
if not POINT:
    sp = 1 - 0.55*C
    finger(at(0.60, 0.235, -0.015), 17*sp, [.44, .32, .22], [mix(-14, 58), mix(30, 74), mix(20, 46)], [.112, .088, .070, .052], .42, 48)
    finger(at(0.66, 0.075, -0.045), 4*sp, [.49, .36, .23], [mix(-10, 62), mix(28, 76), mix(20, 48)], [.116, .092, .073, .054], .46, 50)
    finger(at(0.62, -0.085, -0.035), -9*sp, [.46, .34, .22], [mix(-4, 66), mix(30, 78), mix(22, 48)], [.110, .086, .069, .051], .43, 50)
    finger(at(0.53, -0.225, 0.00), -25*sp, [.38, .26, .19], [mix(4, 70), mix(32, 78), mix(24, 48)], [.098, .074, .060, .046], .38, 50)
    TH = finger(at(0.10, 0.20, 0.05), mix(60, 40), [.34, .34, .25], [mix(6, 30), mix(6, 34), mix(14, 44)], [.135, .096, .078, .056], .38, 44, up=(p*0.75 - u*0.35)/np.linalg.norm(p*0.75 - u*0.35))
else:
    finger(at(0.60, 0.235, -0.015), 3, [.48, .38, .26], [-6, 5, 6], [.118, .094, .080, .062], .50, 20)
    finger(at(0.64, 0.045, -0.05), -2, [.46, .36, .22], [38, 74, 44], [.104, .082, .066, .050], .34, 50)
    finger(at(0.60, -0.140, -0.035), -9, [.44, .34, .21], [46, 76, 46], [.100, .078, .063, .048], .32, 50)
    finger(at(0.50, -0.310, 0.00), -18, [.37, .27, .18], [54, 78, 46], [.090, .070, .057, .044], .28, 50)
    TH = finger(at(0.10, 0.20, 0.05), 34, [.34, .32, .24], [24, 40, 40], [.135, .096, .078, .056], .34, 40, up=(p*0.75 - u*0.45)/np.linalg.norm(p*0.75 - u*0.45))
EL = W + np.array([-2.0, 0.10, -0.10]); FARX = W + np.array([-4.6, 0.10, -0.10])
def hand(P):
    d = tube(P, [(*at(-0.10, 0, 0), .215), (*at(0.10, 0.02, 0), .20), (*at(0.32, 0.02, 0), .20), (*at(0.55, 0.0, 0.0), .15)], 6)*1.0
    for i, z in enumerate((0.225, 0.075, -0.08, -0.215)): d = smin(d, tube(P, [(*at(-0.02, z*0.42, -0.02), .115), (*at(0.28, z*0.80, -0.035), .108), (*(chains[i][0][0]), chains[i][1][0]*1.02)], 6), 0.09)      # metacarpals
    d = smin(d, ell(P, at(0.22, 0.02, 0.10), (.30, .22, .22)), 0.12)                                                   # the heel of the palm
    d = smin(d, tube(P, [(*at(0.02, 0.10, 0.06), .13), (*at(0.12, 0.20, 0.07), .15), (*TH[1], .10)], 6), 0.10)          # the thumb's root
    for J, r, _ in chains:
        fd = None
        for k in range(len(J)-1):
            a, b = J[k], J[k+1]; m = (a+b)/2; w = 0.80; s = smin(cone(P, a, m, r[k], (r[k]+r[k+1])/2*w), cone(P, m, b, (r[k]+r[k+1])/2*w, r[k+1]), 0.05); fd = s if fd is None else smin(fd, s, 0.035)
        for k in range(1, len(J)-1): fd = smin(fd, length(P[0]-J[k][0], P[1]-J[k][1], P[2]-J[k][2]) - r[k]*(1.04 if POINT else 1.13), 0.045)   # the joints swell, they are not hinges
        d = smin(d, fd, 0.055)
        kn = J[0] - p*0.045; d = smin(d, length(P[0]-kn[0], P[1]-kn[1], P[2]-kn[2]) - r[0]*(0.70 if POINT else 0.86), 0.06)
        t0, t1 = J[-2], J[-1]; b = t1 + (t1-t0)*0.10; d = smin(d, cone(P, t1, b, r[-1]*1.06, r[-1]*0.96), 0.02)            # the cuticle, a rim of flesh round the talon
    for i in range(4):                                                                                                 # extensor tendons, wrist to knuckle, standing out
        k = chains[i][0][0] - p*(chains[i][1][0]*0.98); s = at(-0.06, (0.10, 0.035, -0.035, -0.10)[i], -0.205); m = at(0.27, (0.17, 0.055, -0.055, -0.155)[i], -0.165)
        d = smin(d, tube(P, [(*s, .020), (*m, .024), (*k, .020)], 8), 0.035)
    # the forearm: two bellies and the ridge of the bone
    FA = .74 if POINT else 1.0
    d = smin(d, tube(P, [(*at(-0.05, 0, 0), .205), (*(W + B([-0.45, 0.02, 0.0])), .215*FA), (*(W + B([-1.0, 0.04, 0.02])), .30*FA), (*(W + B([-1.7, 0.06, 0.02])), .375*FA), (*(W + B([-2.6, 0.08, 0.0])), .40*FA), (*(W + B([-4.6, 0.10, 0.0])), .42*FA)], 16), 0.10)
    d = smin(d, tube(P, [(*(W + B([-0.35, -0.10, 0.12])), .06*FA), (*(W + B([-0.9, -0.12, 0.20])), .15*FA), (*(W + B([-1.6, -0.10, 0.27])), .21*FA), (*(W + B([-2.6, 0.0, 0.26])), .20*FA), (*(W + B([-3.6, 0.05, 0.22])), .16*FA)], 14), 0.09)
    d = smin(d, tube(P, [(*(W + B([-0.30, -0.10, -0.10])), .05*FA), (*(W + B([-0.9, -0.14, -0.19])), .13*FA), (*(W + B([-1.7, -0.12, -0.27])), .20*FA), (*(W + B([-2.7, 0.0, -0.28])), .20*FA), (*(W + B([-3.8, 0.05, -0.22])), .16*FA)], 14), 0.09)
    if POINT:                                                # cords standing along the arm, from wrist to elbow
        for q0, w in ((-.26, .16), (-.02, .22), (.22, .16)): d = smin(d, tube(P, [(*(W + B([-.1, -.17, q0*.5])), .03), (*(W + B([-.7, -.22, q0*.8])), .055), (*(W + B([-1.5, -.27, q0*1.1])), .075), (*(W + B([-2.6, -.28, q0*1.2])), .07)], 12), .05)
    for pts in ([(-0.12, -0.21, 0.06), (-0.5, -0.24, 0.04), (-0.85, -0.27, 0.10), (-1.3, -0.34, 0.06), (-1.9, -0.36, 0.12), (-2.8, -0.38, 0.05)], [(-0.5, -0.24, 0.04), (-0.8, -0.27, -0.04), (-1.2, -0.31, -0.10), (-1.7, -0.36, -0.08), (-2.4, -0.38, -0.16)], [(-0.15, -0.17, -0.09), (-0.6, -0.22, -0.13), (-1.0, -0.28, -0.22)]):
        d = smin(d, tube(P, [(*(W + B(q)), .024) for q in pts], 14), 0.035)
    for pts in ([(0.02, 0.05), (0.14, 0.12), (0.30, 0.115), (0.44, 0.16)], [(0.14, 0.12), (0.22, 0.02), (0.36, -0.005), (0.48, 0.0)], [(0.05, -0.06), (0.20, -0.115), (0.36, -0.13)]):      # veins on the back
        d = smin(d, tube(P, [(*at(a, b, -0.205 + 0.05*a), .013) for a, b in pts], 10), 0.022)
    return d
Kn = np.array([q for J, r, _ in chains for q in J[1:-1]])
def skin(co, no):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]; wx, wz = x + 0.10*noise(x*3.1, y*3.1, z*3.1 + 7), z + 0.10*noise(x*2.7 + 4, y*2.7, z*2.7); far = np.clip((-0.5 - (co - W)@AX[0] - 0.02)/1.0, 0, 1)
    d = (0.008 + 0.010*far)*fbm(x*5, y*5, z*5, 4) - (0.020 + 0.016*far)*np.clip(ridged(wx*5, y*5, wz*7, 4) - 0.56, 0, 1) + 0.009*(ridged(wx*13, y*13, wz*13, 4) - 0.45) - 0.007*np.clip(ridged(wx*30, y*30, wz*30, 2) - 0.45, 0, 1)
    dk = np.min(np.stack([np.sqrt((x-k[0])**2 + (y-k[1])**2 + (z-k[2])**2) for k in Kn]), 0); d -= 0.010*bump01(dk - 0.05, 0.055)*np.clip(np.sin((x*0.9 + y*0.4 + z*0.5)*110 + 2*noise(x*8, y*8, z*8)), 0, 1)   # creases over the knuckles
    return d
BOX = ((-1.6, -2.2, -3.4), (3.2, 3.4, 1.3)) if POINT else ((X0 - 0.3 if FULL else -1.9, -1.0, -1.35), (1.5, 1.3, 1.05))
hd = mesh("hand", hand, *BOX, RES, skin)
tips = np.array([J[-1] for J, _, _ in chains])
def coat(co, no):
    n = fbm(co[:, 0]*2.2, co[:, 1]*2.2, co[:, 2]*2.2 + 3, 4); dt = np.min(np.stack([np.linalg.norm(co - t, axis=1) for t in tips]), 0)
    burnt = np.clip(1 - (dt - 0.10)/0.50, 0, 1); kn = np.min(np.stack([np.linalg.norm(co - k, axis=1) for k in Kn]), 0); return np.clip(0.45 + 0.5*n + 0.4*bump01(kn - 0.06, 0.08) - 0.3*burnt, 0, 1), np.clip(0.10 + 0.95*burnt**1.3 + 0.8*n + 0.25*np.clip(no[:, 2], 0, 1), 0, 1), cracks(co*1.35)
paint(hd, "coat", coat); mk = hide_material(); mk.on(hd)
ts = []
for J, r, t in chains:
    q = [(*(t[0] - (t[1]-t[0])*0.4), r[-1]*0.80)] + [(*t[i], r[-1]*(0.88, .84, .70, .50, .27, .02)[i]) for i in range(6)]; ts.append(sweep("talon", q, 40, 20, lambda U, A: 1 + 0.05*np.cos(A*2) + 0.02*np.sin(U*30)))
(talon_material() if POINT else talon_material((0.16, 0.085, 0.040), (0.62, 0.40, 0.20))).on(*ts)      # old horn: they are what hurts, and must show against the dark
if POINT:
    sp = []
    for i, q in enumerate((-.7, -1.15, -1.65, -2.2)):
        a = W + B([q, -.02, .30 + .05*i]); b = a + B([-.10, -.06, .26 + .04*i]); m_ = (a+b)/2 + B([.03, 0, 0]); sp.append(sweep("spur", [(*a, .085), (*m_, .05), (*b, .003)], 30, 18, lambda u, A: 1 + .10*np.sin(u*40)*(1-u)))
        a = W + B([q - .2, -.32, -.02]); b = a + B([-.12, -.24, .0]); m_ = (a+b)/2 + B([.03, 0, 0]); sp.append(sweep("spur", [(*a, .07), (*m_, .04), (*b, .003)], 30, 18))
    horn_material().on(*sp)
if PASS == "base":
    area((0.4, -2.6, -3.0), (0, -0.2, 0), 1.3, 210, (1.0, 0.34, 0.11), "pit"); area((2.6, 1.6, 0.4), (0, 0, 0), 1.3, 170, (1.0, 0.13, 0.035), "rim"); area((-0.6, 1.8, 2.6), (0, 0, 0), 1.4, 70, (1.0, 0.13, 0.04), "back"); area((0, -3.0, 4.6), (0, 0, 0), 1.6, 34, (0.55, 0.42, 0.70), "cold")
elif PASS == "fire": area((0.3, -1.8, -2.0), (0, -0.1, 0), 0.8, 190, (1.0, 0.42, 0.12), "fire")
elif PASS == "cracks": crack_pass([hd], 3.4)
if POINT: S.render.resolution_x, S.render.resolution_y = int(300*PX), int(320*PX); camera(3.0, (0.35, -0.75), 4.6, 0, -0.6)
else: camera(X1 - X0, ((X0+X1)/2, (Z0+Z1)/2), 14, 0, -0.2)
render(os.path.join(OUT, NAME + ".png"))
