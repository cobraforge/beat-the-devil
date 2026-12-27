import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
"""black plate: the Warden and his knights, a part at a time. 1 = 100 px of the Warden; origin his centre. part=..."""
PART = opt("part", "back"); Rk = opt("rk", 1.0); SPP = opt("spp", 64); PX = opt("px", 2.0); NAME = opt("name", PART)
# part: (x0, x1, z0, z1) of the frame, voxel
FR = dict(back=(-1.5, 1.5, -2.5, 1.5, .014), front=(-1.5, 1.5, -2.5, 1.5, .013), helm=(-1.5, 1.5, -.1, 1.5, .013), pauldron=(0, 1.5, -.7, 1.0, .013), upper=(-.22, .62, -.22, .22, .006), fore=(-.22, .62, -.22, .22, .006), fist=(-.24, .34, -.22, .22, .005), lamp=(-.30, .30, -.34, .42, .006), shutter=(-.30, .30, -.34, .42, .006), ball=(-.30, .30, -.30, .30, .006),
          kbody=(-.30, .30, -.22, .50, .006), khelm=(-.28, .28, -.10, .44, .0055), kthigh=(-.10, .28, -.10, .10, .004), kshin=(-.10, .28, -.10, .10, .004), kboot=(-.10, .16, -.10, .08, .004), trident=(-.16, .16, -.34, .06, .004), xbow=(-.20, .30, -.20, .20, .004), fork=(-.26, .26, -.78, .30, .006), cage=(-.30, .30, -.30, .36, .006))
X0, X1, Z0, Z1, RES = FR[PART]; RES *= Rk
S = scene(int(round((X1-X0)*100*PX)), int(round((Z1-Z0)*100*PX)), SPP); S.view_settings.view_transform = "Standard"
def steel(name="steel", dark=1.0, rust=0.35, heat=None):
    m = M(name); v = m.coord(); n = m.noise(v, 7, 8, .6, .4); sc = m.noise(m.coord((3, 3, 40)), 6, 6, .7); pt = m.point()
    base = m.mix(m.ramp(n, [(0.45, 0.0), (0.75, rust)]), (0.17*dark, 0.155*dark, 0.165*dark), (0.10*dark, 0.045*dark, 0.028*dark)); base = m.mix(1.0, base, m.ramp(pt, [(0.42, 0.10), (0.50, 0.75), (0.58, 2.2)]), 'MULTIPLY')
    m.set(Base_Color=base, Metallic=1.0, Roughness=m.math('ADD', m.ramp(n, [(0.3, 0.24), (0.7, 0.46)]), m.math('MULTIPLY', sc, 0.10)), Normal=m.bump(m.noise(v, 34, 6), 0.22, 0.008, m.bump(m.noise(v, 5, 4), 0.35, 0.03)))
    if heat: m.set(Emission_Color=heat[0], Emission_Strength=heat[1](m))
    return m
def cloth():
    m = M("cloth"); v = m.coord(); w = m.n('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 60; m.link(v, w.inputs['Vector']); m.set(Specular_IOR_Level=0.1, Base_Color=m.ramp(m.noise(v, 4, 6), [(0.3, (0.012, 0.004, 0.005)), (0.7, (0.050, 0.011, 0.012))]), Roughness=0.85, Sheen_Weight=0.05, Sheen_Tint=(0.5, 0.2, 0.15), Normal=m.bump(w.outputs[0], 0.15, 0.004)); return m
def bone(): from hide import horn_material; return horn_material("whorn", 2.4)
def spike(a, b, r, mat, bend=(0, 0, 0), mir=False):
    a, b = np.array(a, float), np.array(b, float); m = (a+b)/2 + np.array(bend); o = sweep("spike", [(*a, r), (*m, r*0.62), (*b, r*0.02)], 24, 16); mat.on(o); return [o, mirrored(o)] if mir else [o]
def shell(P, c, r, t, rot=None): return np.abs(ell(P, c, r, rot)) - t
wear = lambda co, no: 0.0035*fbm(co[:, 0]*7, co[:, 1]*7, co[:, 2]*7, 3) - 0.004*np.clip(ridged(co[:, 0]*3, co[:, 1]*3, co[:, 2]*3, 3) - .62, 0, 1)
st = steel(); rv = []
def rivets(pts, r=.017):
    for q in pts:
        for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(s*q[0], q[1], q[2]), segments=12, ring_count=8); o = bpy.context.object; bpy.ops.object.shade_smooth(); st.on(o)
def helm(P, sc=1.0, z0=0.60):
    x, y, z = np.abs(P[0])/sc, P[1]/sc, (P[2] - z0)/sc; Q = (x, y, z)
    d = ell(Q, (0, 0.02, 0.06), (.205, .25, .30)); d = smax(d, -(z + 0.235), 0.02); d = smin(d, smax(ell(Q, (0, -0.05, -0.07), (.175, .235, .21)), -(z + .26), .02), 0.03)
    d = smin(d, cone(Q, (0, -0.265, 0.0), (0, -0.25, -0.24), .020, .012), 0.05); d = smin(d, tube(Q, [(0, -.20, .20, .014), (0, -.08, .345, .020), (0, .12, .345, .016)], 8), 0.03)       # a keel down the visor, a comb over the skull
    sl = np.abs(z - 0.012 - 0.30*(x - 0.09)) - 0.017; slit = np.maximum(np.maximum(sl, x - 0.175), 0.012 - x); slit = np.maximum(slit, y + 0.02); d = smax(d, -slit, 0.008)
    brow = tube(Q, [(0.0, -.268, .035, .015), (.09, -.245, .058, .016), (.175, -.17, .092, .013), (.205, -.06, .10, .010)], 8); d = smin(d, brow, 0.012)
    for i in range(4):
        for j in range(3): d = np.maximum(d, -(np.hypot(x - .055 - .028*j, z + .085 + .034*i + .01*j) - .0085))
    return d*sc
def lames(P, c, r, n, step, t=.012):                         # overlapping plates, each rim turned up
    d = None
    for i in range(n):
        k = 1 - .13*i; s = np.abs(ell(P, (c[0] + step[0]*i, c[1], c[2] + step[2]*i), (r[0]*k, r[1]*k, r[2]*k))) - t; cut = P[2] - (c[2] + step[2]*i - r[2]*.10); s = np.maximum(s, -cut); rim = np.abs(cut) - .012; s = np.minimum(s, np.maximum(np.abs(ell(P, (c[0] + step[0]*i, c[1], c[2] + step[2]*i), (r[0]*k, r[1]*k, r[2]*k))) - t*1.9, rim)); d = s if d is None else np.minimum(d, s)
    return d
def tilted(P, c=(.78, .06, .10), a=-.34):                    # the shoulder's own frame, dropped outward
    x, z = np.abs(P[0]) - c[0], P[2] - c[2]; ca, sa = math.cos(a), math.sin(a); return (ca*x + sa*z*1.0, P[1] - c[1], -sa*x + ca*z)
def torso(P, k=1.0):
    x, y, z = np.abs(P[0]), P[1], P[2]; Q = (x, y, z)
    d = ell(Q, (0, .06, .02), (.70, .36, .40)); d = smin(d, ell(Q, (.24, -.06, -.02), (.34, .27, .33)), .06); d = smin(d, ell(Q, (0, .07, -.52), (.37, .25, .46)), .16); d = smin(d, cone(Q, (0, -.33, .22), (0, -.27, -.78), .03, .02), .09)      # breastplate, waist, its keel
    for i, zt in enumerate((-.26, -.40, -.54)):                                                                          # three plates down the belly, each edge a raised chevron
        d = smin(d, tube(Q, [(0, -.27 + .02*i, zt - .07, .015), (.16, -.24 + .02*i, zt - .01, .015), (.33 - .03*i, -.10, zt + .09, .013), (.42 - .03*i, .04, zt + .13, .010)], 9), .010)
    for i in range(3): d = smin(d, tube(Q, [(.07 + .05*i, -.31, -.16 + .01*i, .004), (.17 + .11*i, -.33 + .03*i, .06, .014), (.24 + .17*i, -.22 + .07*i, .28, .006)], 9), .022)   # flutes over each breast
    d = smin(d, tube(Q, [(0, -.30, .30, .02), (.22, -.24, .34, .022), (.40, -.08, .30, .02)], 8), .02)
    g = np.maximum(np.abs(ell(Q, (0, .05, .36), (.27, .26, .22))) - .014, z - .47); d = np.minimum(d, g); d = np.minimum(d, np.maximum(np.abs(np.hypot(x, y - .05) - .235) - .012, np.abs(z - .47) - .016))
    for i in range(4):                                                                                                    # faulds: hoops flaring over the hips
        zt = -.86 - .125*i; rr = .385 + .055*i; h = np.hypot(x/1.0, (y - .06)/.72) - (rr + .16*np.clip(zt + .02 - z, 0, .2)); s = np.maximum(np.abs(h) - .013, np.abs(z - zt + .07) - .085); s = np.minimum(s, np.maximum(np.abs(h) - .024, np.abs(z - zt + .145) - .010)); d = np.minimum(d, s)
    b = np.maximum(np.abs(np.hypot(x, (y - .06)/.72) - .40) - .03, np.abs(z + .82) - .045); return np.minimum(d, b)
def cloak(P):
    x, y, z = P; k = np.clip((.30 - z)/2.6, 0, 1); w = .78 + .42*k**.8; f = .15*np.sin(x*10 + 1.2*np.sin(z*1.5) + 2.4*noise(x*1.5, z*.5, 0*x)) + .055*np.sin(x*23 + z*1.6); yy = .46 + .12*k + (.5 + .5*k)*f - .38*np.clip(np.abs(x)/w - .55, 0, 1)**2
    tat = -2.25 + .55*fbm(x*3.2, x*0 + 3, x*0, 4) + .25*np.abs(np.sin(x*7.3)); return np.maximum(np.maximum(np.maximum(np.maximum(np.abs(y - yy) - .032, np.abs(x) - w), z - .38), tat - z)*.5, -9)
def arm(P, L, ra, rb):                                       # a limb of plate from the origin along +x
    x, y, z = P; Q = P; d = np.minimum(cone(Q, (0, 0, 0), (L, 0, 0), ra, rb), 9); d = smin(d, tube(Q, [(L*.10, -ra*.95, 0, .010), (L*.5, -(ra+rb)/2*.98, 0, .014), (L*.95, -rb*.96, 0, .008)], 6), .03)
    for u in (.12, .46, .84): r = ra + (rb-ra)*u; d = np.minimum(d, np.maximum(np.abs(np.hypot(y, z) - r) - .012, np.abs(x - L*u) - .012))
    return d
meshes = []
if PART == "back":
    c = mesh("cloak", cloak, (-1.4, .0, -2.6), (1.4, .85, .5), RES*1.2, None, slack=5); cloth().on(c); t = mesh("torso", torso, (-.72, -.42, -1.45), (.72, .55, .62), RES, wear, sym=True, slack=3); st.on(t)
    rivets([(.10 + .09*i, -.235 - .0*i + .02*i*i*.35, -.82) for i in range(4)]); rivets([(.10, -.30, .22), (.25, -.27, .20), (.38, -.17, .14)], .014)
    ky = steel("key", 1.3, .8)
    bpy.ops.mesh.primitive_torus_add(location=(-.20, -.31, -.93), rotation=(math.pi/2, 0, 0), major_radius=.055, minor_radius=.008); ky.on(bpy.context.object)
    for i, a in enumerate((-.32, .02, .34)):
        b = np.array([-.20, -.325 - .01*i, -.985]); e = b + np.array([math.sin(a)*.20, 0, -math.cos(a)*.20]); ky.on(sweep("k", [(*b, .010), (*((b+e)/2), .009), (*e, .009)], 6, 8)); ky.on(sweep("kb", [(*(e + [0, 0, .01]), .012), (*(e + [.02, 0, .01]), .012), (*(e + [.045, 0, .01]), .012)], 4, 6))
elif PART in ("front", "helm", "pauldron"):
    HM, PD = PART != "pauldron", PART != "helm"
    if HM:
        h = mesh("helm", lambda P: helm(P, 1.24, .59), (-.36, -.40, .22), (.36, .48, 1.15), RES*.6, wear, sym=True, slack=3); st.on(h)
    if HM:
        bk = mesh("dark", lambda P: ell(P, (0, .06, .60), (.21, .20, .20)), (-.3, -.2, .35), (.3, .35, .85), .02); mm = M("void"); mm.set(Base_Color=(0, 0, 0), Roughness=1.0, Specular_IOR_Level=0); mm.on(bk)
    if PD:
        pd = mesh("pauldron", lambda P: lames(tilted(P), (0, 0, 0), (.50, .42, .36), 4, (.030, 0, -.105)), (-1.45, -.45, -.75), (1.45, .6, .72), RES*.9, wear, sym=True, slack=3); st.on(pd)
    if PD:
        rg = mesh("ridges", lambda P: np.minimum(np.minimum(tube((np.abs(P[0]), P[1], P[2]), [(.42, -.16, .36, .010), (.62, -.31, .33, .022), (.86, -.36, .20, .022), (1.12, -.28, .00, .012)], 10), tube((np.abs(P[0]), P[1], P[2]), [(.46, .0, .46, .010), (.72, -.19, .43, .018), (.98, -.24, .27, .016), (1.20, -.14, .06, .010)], 10)), 9), (-1.3, -.5, -.1), (1.3, .3, .5), RES*.8, None, sym=True); st.on(rg)
    if PD:
        rivets([(.44 + .10*i, -.30 - .055*math.sin(i*.6), .17 - .042*i) for i in range(6)], .015)
    if PD:
        for a, b, r, bn in (((.66, .02, .44), (.72, -.02, .80), .062, (.03, 0, 0)), ((.92, .02, .36), (1.10, -.02, .68), .058, (.04, 0, 0)), ((1.10, .02, .18), (1.40, -.02, .36), .050, (.02, 0, .04))): spike(a, b, r, st, bn, True)
    if HM:
        hn = sweep("horn", [(.15, .03, .76, .100), (.36, .03, .86, .098), (.66, .00, .88, .074), (.93, -.04, 1.00, .052), (1.05, -.06, 1.22, .026), (1.04, -.06, 1.40, .003)], 200, 40, lambda U, A: 1 + np.clip(1.1 - U*1.2, 0, 1)*(.05*np.sin(U*130)) + .03*np.sin(A*5 + U*6)); bone().on(hn); mirrored(hn)
elif PART in ("upper", "fore"):
    L, a, b = (.40, .135, .115) if PART == "upper" else (.38, .125, .095); m = mesh("arm", lambda P: arm(P, L, a, b), (-.2, -.2, -.2), (.6, .2, .2), RES, wear, slack=3); st.on(m)
    if PART == "fore":                                       # the couter over the elbow, a spike on its point
        q = mesh("couter", lambda P: smin(ell(P, (0, -.01, 0), (.092, .115, .110)), np.maximum(np.abs(ell(P, (.01, -.02, 0), (.125, .12, .15))) - .008, P[1] + .035), .01), (-.2, -.2, -.2), (.2, .2, .2), RES, wear); st.on(q); spike((-.06, -.06, 0), (-.20, -.08, 0), .042, st)
elif PART == "fist":
    def fist(P):
        d = smin(ell(P, (.05, 0, 0), (.095, .085, .085)), cone(P, (-.14, 0, 0), (-.03, 0, 0), .125, .085), .02)
        for i in range(4): z = .066 - .044*i; d = smin(d, tube(P, [(.09, -.07, z, .024), (.15, -.045, z, .024), (.155, .01, z, .022), (.10, .03, z, .02)], 7), .008); d = np.minimum(d, length(P[0] - .115, P[1] + .080, P[2] - z) - .021)
        return smin(d, tube(P, [(.0, -.06, .085, .028), (.07, -.085, .070, .028), (.12, -.085, .035, .024)], 6), .01)
    m = mesh("fist", fist, (-.26, -.2, -.2), (.3, .2, .2), RES, wear); st.on(m)
elif PART == "lamp":
    def lampf(P):
        x, y, z = P; r = np.hypot(x, y); d = np.maximum(np.abs(r - .165) - .012, np.abs(z + .225) - .022); d = np.minimum(d, np.maximum(r - .185, np.abs(z + .250) - .018)); d = np.minimum(d, np.maximum(r - .175, np.abs(z - .205) - .018))
        cone_ = np.maximum(r - (.20 - .62*np.clip(z - .215, 0, 1)), np.maximum(.215 - z, z - .36)); d = np.minimum(d, cone_*.8); a = np.arctan2(y, x); k = 8; aa = (a/(2*np.pi)*k - np.floor(a/(2*np.pi)*k) - .5)*2*np.pi/k; bx = r*np.cos(aa) - (.165 + .02*np.cos(z*6.5)); bar = np.maximum(np.hypot(bx, r*np.sin(aa)) - .013, np.abs(z) - .22); d = np.minimum(d, bar)
        return np.minimum(d, np.hypot(np.hypot(x, z - .385) - .034, y) - .010)
    m = mesh("lamp", lampf, (-.28, -.28, -.32), (.28, .28, .46), RES, lambda c, n: wear(c, n)*.6, slack=3); steel("brass", 1.25, .7).on(m)
elif PART == "shutter":
    m = mesh("sh", lambda P: np.maximum(np.maximum(np.maximum(np.abs(np.hypot(P[0], P[1]) - .150) - .008, np.abs(P[2]) - .195), P[1]), -P[0] - 0.0) , (-.05, -.2, -.25), (.25, .05, .25), RES*.7, lambda c, n: wear(c, n)*.5, slack=4); st.on(m)
    for z in (-.12, 0, .12): bpy.ops.mesh.primitive_uv_sphere_add(radius=.012, location=(.075, -.135, z), segments=10, ring_count=6); st.on(bpy.context.object)
elif PART == "ball":
    m = mesh("ball", lambda P: smin(length(*P) - .125, np.maximum(np.abs(length(*P) - .128) - .010, np.minimum(np.abs(P[2]), np.abs(P[0]*.7 + P[1]*.7)) - .016), .006), (-.2, -.2, -.2), (.2, .2, .2), RES, wear); st.on(m); rg = np.random.default_rng(3); g = (1 + 5**.5)/2
    for v in [(0, s1, s2*g) for s1 in (-1, 1) for s2 in (-1, 1)] + [(s1, s2*g, 0) for s1 in (-1, 1) for s2 in (-1, 1)] + [(s2*g, 0, s1) for s1 in (-1, 1) for s2 in (-1, 1)]: v = np.array(v)/np.linalg.norm(v); spike(v*.10, v*.235, .036, st)
elif PART == "kbody":
    b = mesh("kb", lambda P: torso((P[0]/.30, P[1]/.30, (P[2] - .25)/.30))*.30, (-.28, -.2, -.2), (.28, .25, .48), RES, lambda c, n: wear(c, n)*.5, sym=True, slack=3); st.on(b)
    p = mesh("kp", lambda P: lames((np.abs(P[0]), P[1], P[2]), (.165, .02, .335), (.095, .105, .085), 3, (.014, 0, -.030), .006), (-.32, -.15, .1), (.32, .18, .46), RES*.8, None, sym=True, slack=3); st.on(p); spike((.17, .01, .40), (.255, 0, .50), .018, st, (.01, 0, -.01), True)
elif PART == "khelm":
    h = mesh("kh", lambda P: helm(P, .46, .115), (-.16, -.18, -.06), (.16, .2, .32), RES*.7, None, sym=True, slack=3); st.on(h); hn = sweep("horn", [(.05, .01, .18, .030), (.12, .01, .195, .029), (.165, 0, .25, .020), (.15, -.01, .345, .002)], 90, 24, lambda U, A: 1 + .05*np.sin(U*80)*(1 - U)); bone().on(hn); mirrored(hn)
elif PART in ("kthigh", "kshin"):
    a, b = (.058, .048) if PART == "kthigh" else (.050, .038); m = mesh("k", lambda P: smin(arm(P, .17, a, b), ell(P, (0 if PART == "kshin" else -.01, -.015, 0), (.052, .055, .056)), .008), (-.1, -.1, -.1), (.28, .1, .1), RES, None, slack=3); st.on(m)
elif PART == "kboot": m = mesh("k", lambda P: np.maximum(smin(tube(P, [(-.03, 0, -.02, .040), (.03, -.01, -.035, .036), (.095, -.01, -.052, .020)], 6), length(P[0] + .02, P[1], P[2]) - .042, .02), -.068 - P[2]), (-.1, -.1, -.1), (.16, .1, .08), RES, None); st.on(m)
elif PART in ("trident", "fork"):
    k = 1.0 if PART == "trident" else 1.9; hot = PART == "fork"
    def tr(P):
        x, y, z = np.abs(P[0])/k, P[1]/k, P[2]/k; Q = (x, y, z); d = tube(Q, [(0, 0, -.16, .013), (0, 0, -.08, .014), (0, 0, -.02, .010), (0, 0, .045, .001)], 8); d = smin(d, tube(Q, [(0, 0, -.155, .014), (.055, 0, -.150, .014), (.082, 0, -.105, .013), (.078, 0, -.04, .010), (.070, 0, .015, .001)], 12), .012)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .020, np.abs(y) - .02), np.abs(z + .175) - .022)); return np.minimum(d, cone(Q, (0, 0, -.19), (0, 0, -.60), .0105, .0105))*k
    m = mesh("tr", tr, (-.25, -.08, -.8), (.25, .08, .28), RES, lambda c, n: wear(c, n)*.4, slack=2.5)
    if hot:
        q = steel("hot", 1.0, .5); g = q.n('ShaderNodeNewGeometry'); sx = q.n('ShaderNodeSeparateXYZ'); q.link(g.outputs['Position'], sx.inputs[0]); e = q.ramp(q.math('ADD', q.math('MULTIPLY', sx.outputs['Z'], 1.9), .52), [(0.10, (0, 0, 0)), (0.42, (0.35, 0.02, 0.0)), (0.72, (1.0, 0.16, 0.012)), (1.0, (1.0, 0.55, 0.14))]); q.set(Emission_Color=e, Emission_Strength=1.7); q.on(m)
    else: st.on(m)
elif PART == "xbow":
    wd = M("wood"); wv = wd.coord((1, 6, 6)); wd.set(Base_Color=wd.ramp(wd.noise(wv, 9, 6), [(0.3, (0.030, 0.014, 0.008)), (0.7, (0.12, 0.055, 0.028))]), Roughness=0.5)
    wd.on(sweep("stock", [(-.15, 0, -.012, .020), (-.05, 0, -.004, .018), (.06, 0, 0, .016), (.16, 0, 0, .015)], 16, 12)); st.on(sweep("prod", [(.05, 0, .150, .005), (.115, 0, .085, .011), (.145, 0, 0, .015), (.115, 0, -.085, .011), (.05, 0, -.150, .005)], 30, 12))
elif PART == "cage":
    c = steel("cage", 1.15, .6)
    for i in range(10): a = i/10*2*math.pi + .1; r = .165; c.on(sweep("b", [(r*math.cos(a), r*math.sin(a), -.17, .0085), (r*1.03*math.cos(a), r*1.03*math.sin(a), .02, .0085), (r*.80*math.cos(a), r*.80*math.sin(a), .155, .0085), (r*.25*math.cos(a), r*.25*math.sin(a), .228, .0085), (.01*math.cos(a), .01*math.sin(a), .24, .0085)], 20, 8))
    for z, r, t in ((-.17, .168, .014), (.02, .173, .009), (.135, .142, .008)): bpy.ops.mesh.primitive_torus_add(location=(0, 0, z), major_radius=r, minor_radius=t, major_segments=60); bpy.ops.object.shade_smooth(); c.on(bpy.context.object)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, .275), rotation=(math.pi/2, 0, 0), major_radius=.028, minor_radius=.009); c.on(bpy.context.object)
# light: the fire below, cold above and behind to draw the edges
big = PART in ("back", "front", "helm", "pauldron"); k = 1.0 if big else .16; s = 1.0 if big else .42
area((0, -2.2*s, -2.9*s), (0, -.1, 0), 1.6*s, 130*k, (1.0, .30, .08), "pit"); area((-2.4*s, 1.3*s, .9*s), (0, 0, .1), 1.0*s, 150*k, (.62, .70, 1.0), "rimL"); area((2.4*s, 1.3*s, .9*s), (0, 0, .1), 1.0*s, 150*k, (.62, .70, 1.0), "rimR")
area((-1.0*s, -3.2*s, 2.8*s), (0, 0, .1), 1.5*s, 60*k, (.60, .62, .80), "cold"); area((-3.2*s, -.9*s, -.6*s), (0, 0, -.1), .9*s, 34*k, (1.0, .24, .06), "sideL"); area((3.2*s, -.9*s, -.6*s), (0, 0, -.1), .9*s, 34*k, (1.0, .24, .06), "sideR")
camera(X1 - X0, ((X0+X1)/2, (Z0+Z1)/2), 14, 0, 0); render(os.path.join(OUT, NAME + ".png"))
