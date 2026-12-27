import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
"""the pit: 460 x 680 of the game's px (20 spare all round). layer=far | near, light=base | lava"""
RES = opt("res", 0.075); SPP = opt("spp", 48); PX = opt("px", 1.5); NAME = opt("name", "pit"); LAYER = opt("layer", "all"); LIGHT = opt("light", "base"); HOT = opt("hot", 1.0); SEED = opt("seed", 0.0); HAZE = opt("haze", 0.0075); EXP = opt("exp", 0.0)
S = scene(int(460*PX), int(680*PX), SPP, transparent=(LAYER == "near")); S.view_settings.view_transform = "Standard"; S.view_settings.exposure = EXP
S.cycles.volume_bounces = 1
CZ = -0.9; D0 = 9.0; LAVA = -3.22
SPIRES = [(-1.35, 3.6, 1.55, .50), (-2.1, 6.0, 2.5, .8), (1.75, 5.2, 2.25, .66), (0.62, 8.8, 1.45, .55), (-0.55, 12.0, 1.7, .7), (2.7, 9.5, 3.4, 1.0), (-3.2, 10.0, 3.6, 1.1), (1.0, 14.0, 2.4, 1.0), (-1.7, 15.0, 2.9, 1.1), (1.25, 3.4, .62, .34), (-0.62, 5.4, .55, .34), (0.2, 6.2, .34, .30)]
rg = np.random.default_rng(4)
TITES = [(rg.uniform(-3.4, 3.4), rg.uniform(1.0, 9.0), rg.uniform(0.5, 1.9), rg.uniform(.10, .30)) for _ in range(46)]
def rock(P):
    x, y, z = P; near = np.clip(1 - y/3.0, 0, 1)
    wx, wy, wz = x + 0.5*noise(x*.5, y*.5, z*.5), y + 0.5*noise(x*.5 + 9, y*.5, z*.5), z + 0.35*noise(x*.5, y*.5 + 5, z*.5)
    big = ridged(wx*.42, wy*.42, wz*.26, 5) - 0.55; strat = 0.10*np.sin(wz*5.2 + 1.5*noise(x*.7, y*.7, z*.7)); cols = 0.13*np.abs(np.sin((wx*0.9 + wy)*3.1 + noise(x, y, z*.3)))
    w = 2.42 + 0.15*np.clip(y, 0, 20) + 0.30*np.clip(z - 0.5, -3, 3)*0.18 - 0.5*np.clip((z - 2.2)/2, 0, 1)*np.clip(y/4, 0, 1) - 0.32*np.clip((-2.3 - z)/0.9, 0, 1)
    side = (w - 0.85*big - strat - cols - np.abs(x))*0.62
    back = (17.5 - 1.6*big - y)*0.6; roof = (4.35 - 0.10*y*0 - 0.8*big - z)*0.6
    d = side if LAYER == "near" else np.minimum(np.minimum(side, back), roof)
    for sx, sy, h, r in ([] if LAYER == "near" else SPIRES):
        k = np.clip((z - LAVA)/h, -0.3, 1.2); rad = r*np.clip(1.05 - k, 0, 2)**1.25 + 0.02 + r*0.6*np.clip(0.12 - k, 0, 1)
        q = np.hypot(wx - sx - 0.10*np.sin(z*2 + sx), wy - sy) - rad*(1 + 0.55*big + 0.2*np.sin(np.arctan2(wy - sy, wx - sx)*5 + z*2)); q = np.maximum(q, z - LAVA - h); d = np.minimum(d, q*0.6)
    for sx, sy, h, r in ([(-0.75, 1.0, 1.9, .30), (-2.0, 0.9, 1.5, .30), (1.95, 0.8, 1.7, .34), (1.45, 1.2, 1.1, .2)] if LAYER == "near" else TITES):
        top = 4.2; k = np.clip((top - z)/h, -0.2, 1.3); q = np.hypot(wx - sx, wy - sy) - r*np.clip(1.08 - k, 0, 2)**1.1*(1 + 0.4*big); q = np.maximum(q, top - h - z); d = np.minimum(d, q*0.6)
    return d
def rough(co, no):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]; return 0.075*(ridged(x*1.9, y*1.9, z*1.4, 5) - .5) + 0.035*(ridged(x*5.5, y*5.5, z*4, 4) - .5) + 0.014*fbm(x*14, y*14, z*14, 3)
if LAYER == "near": lo, hi = (-3.4, -1.2, -3.9), (3.4, 2.2, 4.2)
elif LAYER == "far": lo, hi = (-7.5, 2.2, -3.9), (7.5, 19, 4.6)
else: lo, hi = (-7.5, -1.2, -3.9), (7.5, 19, 4.6)
rk = mesh("rock", rock, lo, hi, RES, rough, slack=3.0)
def vein(co, no):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]; low = np.clip((-0.9 - z)/2.0, 0, 1)**1.4
    wx, wy, wz = x + .5*noise(x*1.1, y*1.1, z*1.1), y + .5*noise(x*1.1 + 7, y*1.1, z*1.1), z + .5*noise(x*1.1, y*1.1 + 3, z*1.1)
    c = np.clip((ridged(wx*.9, wy*.9, wz*.6, 2) - 0.735)/0.012, 0, 1); return c*low*(z > LAVA + 0.12), np.clip(-no[:, 2], 0, 1), np.clip((z + 3.3)/3.0, 0, 1)
paint(rk, "coat", vein)
mr = M("rock"); v = mr.coord(); n = mr.noise(v, 1.8, 10, .62, .3); _, ve, un, ht = mr.attr("coat"); pt = mr.point()
base = mr.mix(1.0, mr.ramp(n, [(0.3, (0.020, 0.016, 0.018)), (0.7, (0.085, 0.062, 0.060))]), mr.ramp(pt, [(0.40, 0.10), (0.50, 0.65), (0.58, 1.3)]), 'MULTIPLY')
mr.set(Base_Color=base, Roughness=mr.ramp(n, [(0.3, 0.42), (0.7, 0.75)]), Specular_IOR_Level=0.45, Normal=mr.bump(mr.noise(v, 9, 10, .65), 0.9, 0.14), Emission_Color=(1.0, 0.17, 0.02), Emission_Strength=mr.math('MULTIPLY', ve, 1.6)); mr.on(rk)
# the lake: plates of crust, the cracks between them open and white-hot in places
if LAYER != "near":
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 8, LAVA)); lk = bpy.context.object; lk.scale = (26, 26, 1); ml = M("lava"); tc = ml.n('ShaderNodeNewGeometry'); mp = ml.n('ShaderNodeMapping'); mp.inputs['Location'].default_value = (SEED*0.35, SEED*0.2, SEED); ml.link(tc.outputs['Position'], mp.inputs['Vector']); g = mp.outputs['Vector']
    wn = ml.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.1; wn.inputs['Detail'].default_value = 5; ml.link(g, wn.inputs['Vector']); vm = ml.n('ShaderNodeVectorMath', operation='SCALE'); ml.link(wn.outputs['Color'], vm.inputs[0]); vm.inputs['Scale'].default_value = 0.9; va = ml.n('ShaderNodeVectorMath', operation='ADD'); ml.link(g, va.inputs[0]); ml.link(vm.outputs[0], va.inputs[1]); w = va.outputs[0]
    c1 = ml.ramp(ml.voro(w, 0.62), [(0.0, 1.0), (0.012, 0.55), (0.045, 0.0)]); c2 = ml.ramp(ml.voro(w, 1.9), [(0.0, 1.0), (0.010, 0.4), (0.036, 0.0)]); hv = ml.n('ShaderNodeVectorMath', operation='ADD'); ml.link(g, hv.inputs[0]); hv.inputs[1].default_value = (HOT*13.7, HOT*5.1, HOT*3.3); hot = ml.ramp(ml.noise(hv.outputs[0], 0.62, 3), [(0.42, 0.02), (0.66, 1.0)]) if LIGHT == 'lava' else ml.ramp(ml.noise(g, 0.45, 3), [(0.38, 0.05), (0.68, 1.0)])
    e = ml.math('ADD', ml.math('MULTIPLY', c1, ml.math('ADD', hot, 0.25)), ml.math('MULTIPLY', ml.math('MULTIPLY', c2, 0.42), hot)); em = ml.ramp(e, [(0.0, (0.0, 0.0, 0.0)), (0.25, (0.30, 0.015, 0.0)), (0.6, (1.0, 0.16, 0.012)), (1.0, (1.0, 0.50, 0.10))])
    ml.set(Base_Color=ml.ramp(ml.noise(g, 3.2, 8), [(0.3, (0.012, 0.008, 0.008)), (0.7, (0.055, 0.036, 0.032))]), Roughness=0.42, Normal=ml.bump(ml.noise(w, 4, 10, .6), 0.8, 0.12), Emission_Color=em, Emission_Strength=opt("lava", 2.3)); ml.on(lk)
else:
    area((0, 3.2, -2.9), (0, -1.0, -1.0), 5.0, 210, (1.0, 0.13, 0.025), "lake"); area((0, 0.6, -3.6), (0, 0, 4), 3.4, 60, (1.0, 0.15, 0.025), "under")
if LAYER != "near":
    area((0, 9, LAVA + .15), (0, 9, 6), 9.0, 420, (1.0, 0.15, 0.018), "lake", 12.0)
    vd = bpy.data.materials.new("haze"); vd.use_nodes = True; t = vd.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); pv = t.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = HAZE; pv.inputs['Color'].default_value = (0.9, 0.55, 0.42, 1); pv.inputs['Anisotropy'].default_value = 0.2; t.links.new(pv.outputs[0], o.inputs['Volume'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 9, 0.5)); hb = bpy.context.object; hb.scale = (17, 20, 9); hb.data.materials.append(vd)
if LIGHT == "base": area((0, -3.5, 6.0), (0, 2, 0.5), 3.0, 90, (0.42, 0.40, 0.62), "cold")
cam = camera(4.6, (0, CZ), D0, 0, 0.0); cam.data.shift_y = -CZ/4.6      # the lens slid up: verticals stay vertical, the horizon sits low
render(os.path.join(OUT, NAME + ".png"))
