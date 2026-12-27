import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
"""the gates of heaven. origin: the middle of the threshold. part=frame | leaf | clouds"""
PART = opt("part", "frame"); PX = opt("px", 2.5); W = 0.78; SPR = 1.74                                  # half the opening; where the arch springs
X0, X1, Z0, Z1 = dict(frame=(-1.5, 1.5, -.25, 3.05), leaf=(-.06, .84, -.06, 2.14), clouds=(-2.3, 2.3, -.55, .55))[PART]
S = scene(int((X1-X0)*100*PX), int((Z1-Z0)*100*PX), 96); S.view_settings.view_transform = "Standard"
gd = M("gold"); v = gd.coord(); n = gd.noise(v, 14, 6); gd.set(Base_Color=gd.mix(1.0, gd.ramp(n, [(.3, (.80, .44, .10)), (.7, (1.0, .70, .26))]), gd.ramp(gd.point(), [(.42, .35), (.5, .9), (.6, 1.3)]), 'MULTIPLY'), Metallic=1.0, Roughness=.22, Normal=gd.bump(n, .12, .01))
mb = M("marble"); v = mb.coord(); w = mb.noise(v, 2.4, 10, .6, 2.6); mb.set(Base_Color=mb.mix(1.0, mb.ramp(w, [(.40, (.62, .58, .54)), (.50, (.93, .90, .85)), (.8, (.97, .95, .91))]), mb.ramp(mb.point(), [(.40, .45), (.5, 1.0)]), 'MULTIPLY'), Roughness=.32, Subsurface_Weight=.2, Subsurface_Radius=(.1, .08, .06), Subsurface_Scale=.2)
G = lambda pts, r, n=24: gd.on(sweep("g", [(*p, r) for p in pts], n, 10))
def ball(p, r, m=gd): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=20, ring_count=12); bpy.ops.object.shade_smooth(); m.on(bpy.context.object)
if PART == "frame":
    PXC = W + .16
    def pil(P):
        x, y, z = np.abs(P[0]) - PXC, P[1], P[2]; a = np.arctan2(y, x); r = np.hypot(x, y); R = .100 - .010*np.clip(z/1.7, 0, 1) - .009*np.abs(np.sin(a*10))
        d = np.maximum(r - R, np.abs(z - .86) - .80); d = np.minimum(d, np.maximum(np.maximum(np.abs(x), np.abs(y)) - .155, np.abs(z + .02) - .05)); d = np.minimum(d, np.hypot(np.maximum(r - .115, 0), z - .055) - .024)
        cap = np.maximum(r - (.098 + .075*np.clip((z - 1.50)/.18, 0, 1)**1.6*(1 + .22*np.abs(np.sin(a*4 + (z - 1.5)*0)))), np.abs(z - 1.58) - .085); d = np.minimum(d, cap); d = np.minimum(d, np.maximum(np.maximum(np.abs(x), np.abs(y)) - .165, np.abs(z - 1.70) - .055)); return d
    p = mesh("pil", pil, (-1.2, -.25, -.12), (1.2, .25, 1.8), .008, None, sym=True, slack=3); mb.on(p)
    def arch(P):
        x, y, z = P[0], P[1], P[2] - SPR; r = np.hypot(x, z); prof = np.minimum(np.maximum(np.abs(r - .94) - .10, np.abs(y) - .10), np.minimum(np.hypot(r - .845, y + .10) - .022, np.hypot(r - 1.045, y + .11) - .028)); prof = np.maximum(prof, -(np.hypot(r - .94, y + .125) - .055)); return np.maximum(prof, -z - .04)
    mb.on(mesh("arch", arch, (-1.15, -.22, 1.70), (1.15, .2, 2.9), .009, None, slack=2.5))
    for i in range(17): a = math.pi*i/16; ball((.94*math.cos(a), -.085, SPR + .94*math.sin(a)), .030, gd if i % 2 else mb)
    for i in range(23):
        a = math.pi*(i + .5)/23; L = (.30 if i % 2 else .20)*(1.0 if abs(i - 11) > 2 else 1.25); o = sweep("ray", [(1.07*math.cos(a), .02, SPR + 1.07*math.sin(a), .020), ((1.07 + L*.6)*math.cos(a), .02, SPR + (1.07 + L*.6)*math.sin(a), .012), ((1.07 + L)*math.cos(a), .02, SPR + (1.07 + L)*math.sin(a), .001)], 10, 8); gd.on(o)
    G([(-1.05, -.10, 1.70), (-.4, -.11, 1.70), (.4, -.11, 1.70), (1.05, -.10, 1.70)], .010) if False else None
elif PART == "leaf":                                         # hinged at x = 0, its free edge at W; the crown rises to the middle
    top = lambda x: SPR + .30*math.sin(x/W*math.pi/2)
    G([(0, 0, 0), (0, 0, .9), (0, 0, top(0))], .022); G([(W, 0, 0), (W, 0, 1), (W, 0, top(W))], .020); G([(0, 0, 0.02), (.4, 0, 0.02), (W, 0, 0.02)], .022); G([(W*i/10, 0, top(W*i/10)) for i in range(11)], .022, 40)
    for z in (.18, .84, .98, 1.46): G([(0, 0, z), (.4, 0, z), (W, 0, z)], .013)
    for i in range(1, 8): x = W*i/8; G([(x, 0, .02), (x, 0, .8), (x, 0, top(x))], .0105); ball((x, 0, .91), .024); o = sweep("fin", [(x, 0, top(x), .013), (x, 0, top(x) + .035, .020), (x, 0, top(x) + .11, .001)], 14, 10); gd.on(o)
    def scroll(cx, cz, r, s, f): G([(cx + s*math.cos(a)*r*(1 - a/7.6), -.012, cz + f*math.sin(a)*r*(1 - a/7.6)) for a in np.linspace(0, 6.2, 22)], .0095, 60)
    for i in range(4): cx = W*(i + .5)/4; scroll(cx - .035, 1.60, .072, 1, 1); scroll(cx + .035, 1.60, .072, -1, 1); scroll(cx - .035, .51, .075, 1, 1); scroll(cx + .035, .51, .075, -1, -1); ball((cx, -.01, 1.29), .026); scroll(cx - .035, 1.20, .066, 1, -1); scroll(cx + .035, 1.20, .066, -1, -1)
else:
    rg = np.random.default_rng(5); BL = [(rg.uniform(-1.9, 1.9), rg.uniform(-.1, .3), rg.uniform(-.18, .02), rg.uniform(.14, .30)) for _ in range(34)]
    def cl(P):
        d = None
        for x, y, z, r in BL: r2 = r*(1.1 - .35*abs(x)/1.9); s = length(P[0] - x, P[1] - y, P[2] - z) - r2; d = s if d is None else smin(d, s, .08)
        return d
    c = mesh("cl", cl, (-2.4, -.6, -.6), (2.4, .8, .5), .018, lambda co, no: .07*(ridged(co[:, 0]*3.2, co[:, 1]*3.2, co[:, 2]*3.2, 5) - .5) + .05*fbm(co[:, 0]*5, co[:, 1]*5, co[:, 2]*5, 4)); m = M("cl"); m.set(Base_Color=(.95, .92, .88), Roughness=1.0, Subsurface_Weight=.8, Subsurface_Radius=(.3, .28, .25), Subsurface_Scale=.5, Specular_IOR_Level=0); m.on(c)
area((0, 2.6, 2.2), (0, 0, 1.0), 2.2, 160, (1.0, .92, .76), "within"); area((-2.4, -2.8, 3.4), (0, 0, 1.0), 1.8, 130, (1.0, .95, .86), "keyL"); area((2.6, -2.4, 2.0), (0, 0, .9), 1.6, 60, (1.0, .82, .55), "keyR"); area((0, -2.5, -1.8), (0, 0, .6), 1.6, 34, (1.0, .62, .32), "under")
bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.20, .17, .13, 1)
camera(X1 - X0, ((X0+X1)/2, (Z0+Z1)/2), 14, 0, 0); render(os.path.join(OUT, "F_gate_" + PART + ".png"))
