import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
"""the dungeon under the pit: a vaulted undercroft. 460 x 680 px, the same lens as the pit. light=base | lava"""
RES = opt("res", 0.06); SPP = opt("spp", 64); PX = opt("px", 1.5); NAME = opt("name", "dungeon"); LIGHT = opt("light", "base"); LAYER = opt("layer", "far")
S = scene(int(460*PX), int(680*PX), SPP, transparent=(LAYER == "near")); S.view_settings.view_transform = "Standard"; S.view_settings.exposure = opt("exp", 0.0); S.cycles.max_bounces = 5
CZ, D0, FL = -0.9, 9.0, -3.16; BAY, Y0, HW = 3.0, 1.3, 2.12; END = Y0 + BAY*3 + 0.6
def pointed(a, z, hw, spring, k=1.32):                       # signed distance (inside < 0) of a gothic opening, |a| across, z up
    R = hw*k*1.0; cx = hw - R; up = length(a - cx, 0.0, np.maximum(z - spring, 0)) - R; return np.where(z > spring, up, a - hw)
def stone(P):
    x, y, z = np.abs(P[0]), P[1], P[2]
    prof = pointed(x, z, HW + 0.42, 0.75, 1.30); nave = np.maximum(prof, y - END - 1.4)                                     # the hall
    d = -nave
    yb = (y - Y0) - BAY*np.clip(np.round((y - Y0 - BAY/2)/BAY), 0, 2) - BAY/2                                          # arcades: openings between the piers
    arc = np.maximum(np.maximum(pointed(np.abs(yb), z, 0.98, -0.55, 1.25), np.abs(x - 3.1) - 1.3), Y0 - 0.2 - y); d = np.maximum(d, -arc)
    ya = (y - Y0) - BAY*np.clip(np.round((y - Y0)/BAY), 0, 3)                                                        # piers and the ribs that spring from them
    pier = np.maximum(np.maximum(np.abs(x - HW - 0.52) - 0.46, np.abs(ya) - 0.40), z - 0.95); shaft = np.minimum(np.hypot(x - HW - 0.02, ya) - 0.13, np.minimum(np.hypot(x - HW - 0.12, np.abs(ya) - 0.33) - 0.085, 9))
    shaft = np.maximum(shaft, z - 0.8); base = np.maximum(np.maximum(np.abs(x - HW - 0.45) - 0.66, np.abs(ya) - 0.60), z - (FL + 0.42)); capi = np.maximum(np.maximum(np.abs(x - HW - 0.42) - 0.60 + 0.35*np.abs(z - 0.86), np.abs(ya) - 0.54 + 0.35*np.abs(z - 0.86)), np.abs(z - 0.80) - 0.15)
    d = np.minimum(d, np.minimum(np.minimum(pier, shaft), np.minimum(base, capi)))
    rp = pointed(x, z, HW + 0.02, 0.85, 1.30); rib = np.maximum(np.maximum(np.maximum(-rp, rp - 0.40), np.abs(ya) - 0.26 + 0.10*np.clip((0.12 - rp)/0.12, 0, 1)), 0.75 - z); d = np.minimum(d, rib)
    # the end wall and its three cells
    e = np.maximum(-(y - END), -np.minimum(np.minimum(pointed(np.abs(x), z + 0.0, 0.62, -0.35, 1.3), pointed(np.abs(x - 1.55), z, 0.42, -1.05, 1.3)), 9)); d = np.minimum(d, e)
    fl = z - FL; ch = np.maximum(np.maximum(np.abs(x) - 0.74, 1.75 - y), FL - 0.55 - z); d = np.minimum(d, np.maximum(fl, -ch))      # the floor, and the channel cut in it
    curb = np.maximum(np.maximum(np.abs(np.abs(x) - 0.86) - 0.13, 1.62 - y), z - FL - 0.10); d = np.minimum(d, np.maximum(curb, -(y - 1.62)))
    return d.astype(F)*0.8
def mortar(u, v, bw, bh):
    r = np.floor(v/bh); u2 = u/bw + 0.5*(r % 2); fu = np.abs(u2 - np.floor(u2) - .5)*bw; fv = np.abs(v/bh - r - .5)*bh; e = np.minimum(bw/2 - fu, bh/2 - fv); h = np.sin(np.floor(u2)*12.9898 + r*78.233)*43758.5453; return e, h - np.floor(h)
def blocks(co, no):
    x, y, z = co[:, 0], co[:, 1], co[:, 2]; n = np.abs(no); jit = 0.03*fbm(x*2, y*2, z*2, 3)
    ex, hx = mortar(y + jit, z + jit, .62, .30); ey, hy = mortar(x + jit, z + jit, .62, .30); ez, hz = mortar(x + jit, y + jit, .70, .62)
    k = np.argmax(np.stack([n[:, 0], n[:, 1], n[:, 2]*1.0]), 0); e = np.choose(k, [ex, ey, ez]); h = np.choose(k, [hx, hy, hz]); up = z > 0.95; e = np.where(up & (k == 2), ex, e)
    g = np.clip(1 - e/0.030, 0, 1); round_ = np.clip(1 - e/0.085, 0, 1)**2
    return -0.038*g - 0.020*round_ + 0.022*(h - .5) + 0.030*(ridged(x*2.4, y*2.4, z*2.4, 5) - .5) + 0.012*fbm(x*9, y*9, z*9, 4) - 0.05*np.clip(fbm(x*1.3, y*1.3, z*1.3 + 4, 3) - 0.45, 0, 1)
st = mesh("stone", stone, (-4.6, -1.3, -3.9), (4.6, END + 1.7, 4.4), RES, blocks, slack=2.6)
ms = M("stone"); v = ms.coord(); n = ms.noise(v, 1.6, 10, .62, .3); damp = ms.noise(ms.coord((1, 1, .25)), 2.2, 6)
base = ms.mix(1.0, ms.ramp(n, [(0.3, (0.040, 0.034, 0.036)), (0.7, (0.150, 0.122, 0.112))]), ms.ramp(ms.point(), [(0.40, 0.06), (0.50, 0.60), (0.57, 1.25)]), 'MULTIPLY'); base = ms.mix(ms.ramp(damp, [(0.45, 0.0), (0.70, 0.75)]), base, (0.016, 0.013, 0.015))
ms.set(Base_Color=base, Roughness=ms.ramp(damp, [(0.45, 0.72), (0.70, 0.30)]), Specular_IOR_Level=0.45, Normal=ms.bump(ms.noise(v, 11, 10, .65), 0.6, 0.06)); ms.on(st)
# iron: the bars of the cells and the grilles in the arcades
iron = M("iron"); vi = iron.coord(); ni = iron.noise(vi, 14, 8, .65); iron.set(Base_Color=iron.ramp(ni, [(0.35, (0.028, 0.026, 0.028)), (0.72, (0.120, 0.052, 0.028))]), Metallic=0.75, Roughness=iron.ramp(ni, [(0.3, 0.38), (0.7, 0.75)]), Normal=iron.bump(ni, 0.5, 0.02))
def bar(a, b, r): o = sweep("bar", [(*a, r), (*(np.array(a)*.5 + np.array(b)*.5), r), (*b, r)], 4, 8); iron.on(o)
for cx, hw, top, spr in ((0, .62, 1.0, -0.35), (-1.55, .42, 0.0, -1.05), (1.55, .42, 0.0, -1.05)):
    for i in range(int(hw*2/0.17)): xx = cx - hw + 0.10 + i*0.17; bar((xx, END + .1, FL), (xx, END + .1, top + .3), .024)
    for z in np.arange(FL + .5, top, 0.55): bar((cx - hw, END + .08, z), (cx + hw, END + .08, z), .022)
for s in (-1, 1):
    for b in range(3):
        yc = Y0 + BAY*b + BAY/2
        for i in range(9): bar((s*(HW + .62), yc - .92 + i*.23, FL), (s*(HW + .62), yc - .92 + i*.23, 0.9), .024)
        for z in np.arange(FL + .6, 0.7, 0.72): bar((s*(HW + .60), yc - 1.0, z), (s*(HW + .60), yc + 1.0, z), .022)
# the fire in the channel, and the light of it
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 6.2, FL - 0.34)); lk = bpy.context.object; lk.scale = (1.5, 9.2, 1); ml = M("lava"); tc = ml.n('ShaderNodeNewGeometry'); g = tc.outputs['Position']; wn = ml.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.6; wn.inputs['Detail'].default_value = 5; ml.link(g, wn.inputs['Vector']); vm = ml.n('ShaderNodeVectorMath', operation='SCALE'); ml.link(wn.outputs['Color'], vm.inputs[0]); vm.inputs['Scale'].default_value = 0.7; va = ml.n('ShaderNodeVectorMath', operation='ADD'); ml.link(g, va.inputs[0]); ml.link(vm.outputs[0], va.inputs[1])
c = ml.math('MAXIMUM', ml.ramp(ml.voro(va.outputs[0], 1.5), [(0.0, 1.0), (0.03, 0.55), (0.10, 0.0)]), ml.math('MULTIPLY', ml.ramp(ml.voro(va.outputs[0], 4.2), [(0.0, 1.0), (0.03, 0.4), (0.08, 0.0)]), 0.5)); ml.set(Base_Color=(0.02, 0.012, 0.012), Roughness=0.5, Emission_Color=ml.ramp(c, [(0.0, (0.02, 0.0, 0.0)), (0.3, (0.35, 0.02, 0.0)), (0.7, (1.0, 0.18, 0.014)), (1.0, (1.0, 0.5, 0.1))]), Emission_Strength=opt("lava", 3.0)); ml.on(lk)
area((0, 1.3, FL + .02), (0, -.6, FL + .8), .5, 40, (1.0, .22, .03), "lip", 1.3); area((0, 6.2, FL - 0.25), (0, 6.2, 4), 1.2, 330, (1.0, 0.20, 0.03), "ch", 8.4)
for s in (-1, 1): area((s*3.4, Y0 + BAY*1.5, FL + 0.1), (s*3.2, Y0 + BAY*1.5, 3), 0.8, 80, (1.0, 0.17, 0.03), "aisle", 8.0)
point((0, END + 0.9, -1.6), 0.4, 130, (1.0, 0.24, 0.05), "cell")
area((0, -2.6, -1.6), (0, 0.8, FL), 2.4, 70, (1.0, 0.20, 0.04), "front"); area((0, 0.9, FL + .9), (0, 0.2, FL), 1.6, 34, (1.0, 0.22, 0.04), "spill")
if LIGHT == "base": area((0, 2.6, 4.0), (0, 2.6, -3), 1.0, 120, (0.62, 0.66, 0.90), "sky"); area((0, -3.5, 5.0), (0, 3, 0), 3.0, 90, (0.40, 0.42, 0.62), "cold")
vd = bpy.data.materials.new("haze"); vd.use_nodes = True; t = vd.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); pv = t.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = opt("haze", 0.012); pv.inputs['Color'].default_value = (0.9, 0.62, 0.5, 1); t.links.new(pv.outputs[0], o.inputs['Volume'])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 5, 0.4)); hb = bpy.context.object; hb.scale = (9, 14, 9); hb.data.materials.append(vd)
cam = camera(4.6, (0, CZ), D0, 0, 0.0); cam.data.shift_y = -CZ/4.6
render(os.path.join(OUT, NAME + ".png"))
