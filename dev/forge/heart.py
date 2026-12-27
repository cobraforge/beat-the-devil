import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
"""the heart: a living crystal, its outline the game's own heartPath(0, 0, 1). frame 3 x 3 units"""
S = scene(360, 360, 256); S.view_settings.view_transform = "Standard"
def bz(a, b, c, d, n=60): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.array, (a, b, c, d)); return (1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
R = bz((0, .72), (1.30, -.24), (.62, -1.28), (0, -.46)); R[:, 1] *= -1; seg = [(R[i], R[i+1]) for i in range(len(R)-1)]          # its right half, z up
def out2(x, z):
    d = None
    for a, b in seg: e = b - a; h = np.clip(((x-a[0])*e[0] + (z-a[1])*e[1])/(e@e + 1e-9), 0, 1); q = np.hypot(x-a[0]-e[0]*h, z-a[1]-e[1]*h); d = q if d is None else np.minimum(d, q)
    xs = np.zeros_like(x); inside = np.zeros(x.shape, bool)
    for a, b in seg:
        c = (a[1] > z) != (b[1] > z); inside ^= c & (x < (b[0]-a[0])*(z-a[1])/(b[1]-a[1] + 1e-12) + a[0])
    c0 = (R[0][1] > z) != (R[-1][1] > z); inside ^= c0 & (x < 0); return np.where(inside, -d, d).astype(F)
def heart(P):
    x, y, z = np.abs(P[0]), P[1], P[2]; e = -out2(x, z); r = .42; t = .50*np.sqrt(np.clip(1 - (1 - np.clip(e/r, 0, 1))**2, 0, 1)); return np.where(e > 0, np.abs(y) - t, np.hypot(e, np.maximum(np.abs(y), 0)))*.55
h = mesh("heart", heart, (-1.2, -.7, -.9), (1.2, .7, 1.1), .016, lambda c, n: .012*fbm(c[:, 0]*3, c[:, 1]*3, c[:, 2]*3, 3), sym=True, slack=4)
m = h.modifiers.new("s", 'SMOOTH'); m.factor = .6; m.iterations = 14
k = M("heart"); v = k.coord(); lw = k.n('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .42; n = k.noise(v, 2.6, 6, .55, 1.2)
em = k.mix(lw.outputs['Facing'], (.62, .90, 1.0), (.05, .30, .62)); em = k.mix(1.0, em, k.ramp(n, [(.30, .55), (.62, 1.15)]), 'MULTIPLY')
k.set(Base_Color=(.42, .78, .95), Roughness=.10, Specular_IOR_Level=.9, Coat_Weight=1.0, Coat_Roughness=.04, Emission_Color=em, Emission_Strength=.62, Subsurface_Weight=.4, Subsurface_Radius=(.2, .4, .6), Subsurface_Scale=.4); k.on(h)
area((-2.2, -3.0, 3.0), (0, 0, 0), .9, 150, (1, 1, 1), "key"); area((2.8, -1.6, .8), (0, 0, 0), .7, 60, (.55, .85, 1.0), "side"); area((0, 2.4, 2.4), (0, 0, 0), 1.0, 90, (.7, .95, 1.0), "back"); area((0, -2.0, -3.0), (0, 0, -.2), 1.0, 26, (1.0, .55, .30), "pit")
bpy.data.objects.remove(bpy.data.objects["back"]) if False else None
camera(3.0, (0, 0), 14, 0, 0); render(os.path.join(OUT, "F_heart.png"))
