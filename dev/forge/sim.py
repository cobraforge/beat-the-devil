import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *; import glob, shutil
"""a fluid simulation of burning fuel; the flame integrated along the line of sight into one npz of frames [t, z, x]"""
K = opt("kind", "column"); R = opt("res", 96); N = opt("frames", 40); NZ = opt("noise", 0); PRE = opt("pre", 20); NAME = opt("name", K); OV = opt("ov", "")
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; s.frame_start = 1; s.frame_end = PRE + N
P = dict(size=(1.5, 1.5, 4.5), burn=0.75, vort=0.10, fvort=0.6, ign=1.5, maxt=3.0, alpha=1.0, beta=1.0, fuel=1.0, vel=(0, 0, 1.0), ts=1.0, border="top,left,right,front,back", temp=1.5)
if K == "column": P.update(beta=2.2, alpha=0.4, burn=0.70, fuel=1.35, vel=(0, 0, 2.2))
if K == "breath": P.update(size=(2.7, 1.2, 4.5), burn=0.38, fuel=2.0, vel=(0.0, 0, -9.0), beta=0.8, alpha=0.2, vort=0.25, fvort=0.9)
if K == "jet": P.update(size=(4.8, 1.2, 1.2), burn=0.55, fuel=1.7, vel=(11.0, 0, 0.4), beta=0.4, alpha=0.1, vort=0.2, fvort=0.8, ts=1.0)
if K == "blast": P.update(size=(2.6, 2.6, 2.6), burn=0.75, fuel=2.6, vel=(0, 0, 0), beta=0.35, alpha=0.2, vort=0.4, fvort=1.0)
P.setdefault("g", (0, 0, -9.81))
if K == "column": P.update(beta=2.6, fuel=1.7, burn=0.62, vel=(0, 0, 3.0), size=(1.7, 1.5, 4.5))
if K == "breath": P.update(vel=(3.2, 0, -13.0), g=(-3.0, 0, 30.0), burn=0.34, fuel=2.2, beta=1.4)
if K == "jet": P.update(vel=(17.0, 0, 0.0), g=(-34.0, 0, -2.0), burn=0.50, beta=1.2)
for kv in filter(None, OV.split(",")): a, b = kv.split(":"); P[a] = float(b)
sx, sy, sz = P["size"]
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, sz/2)); dom = bpy.context.object; dom.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
m = dom.modifiers.new("f", 'FLUID'); m.fluid_type = 'DOMAIN'; d = m.domain_settings; d.domain_type = 'GAS'; d.resolution_max = R; d.use_adaptive_domain = False
cache = os.path.join(OUT, "cache_" + NAME); shutil.rmtree(cache, ignore_errors=True); os.makedirs(cache); d.cache_directory = cache; d.cache_type = 'ALL'; d.cache_frame_start = 1; d.cache_frame_end = PRE + N; d.cache_data_format = 'OPENVDB'
d.burning_rate = P["burn"]; d.vorticity = P["vort"]; d.flame_vorticity = P["fvort"]; d.flame_ignition = P["ign"]; d.flame_max_temp = P["maxt"]; d.alpha = P["alpha"]; d.beta = P["beta"]; d.flame_smoke = 0.3; d.use_dissolve_smoke = True; d.dissolve_speed = 20; s.use_gravity = False; d.gravity = P['g']; d.time_scale = P["ts"]; d.cfl_condition = 3.0; d.timesteps_max = 6
for b in ("top", "bottom", "left", "right", "front", "back"): setattr(d, "use_collision_border_" + b, b not in P["border"].split(","))
if K == "breath": d.use_collision_border_bottom = True; d.use_collision_border_right = True
if NZ: d.use_noise = True; d.noise_scale = NZ; d.noise_strength = 1.2; d.noise_pos_scale = 1.6; d.noise_time_anim = 0.3
def flow(loc, r, scale=(1, 1, 1), vel=None, rot=None, stop=None, name="e", tex=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=16); o = bpy.context.object; o.scale = scale
    if rot: o.rotation_euler = rot
    q = o.modifiers.new("f", 'FLUID'); q.fluid_type = 'FLOW'; w = q.flow_settings; w.flow_type = 'FIRE'; w.flow_behavior = 'INFLOW'; w.fuel_amount = P["fuel"]; w.temperature = P["temp"]; w.subframes = 2; w.surface_distance = 0.6; w.volume_density = 1.0
    if vel: w.use_initial_velocity = True; w.velocity_coord = vel; w.velocity_random = 0.35
    if tex:
        t = bpy.data.textures.new(name, 'CLOUDS'); t.noise_scale = r*0.9; t.contrast = 2.2; w.use_texture = True; w.noise_texture = t; w.texture_size = 1.0
        w.texture_offset = 0; w.keyframe_insert("texture_offset", frame=1); w.texture_offset = 6.0; w.keyframe_insert("texture_offset", frame=PRE + N)
    if stop: w.use_inflow = True; w.keyframe_insert("use_inflow", frame=1); w.use_inflow = False; w.keyframe_insert("use_inflow", frame=stop)
    return o
if K == "column": flow((0, 0, 0.10), 0.36, (1.2, 1.0, 0.40), P["vel"])
if K == "breath": flow((-0.72, 0, 4.22), 0.27, (1.35, 0.9, 0.5), P["vel"], stop=PRE + int(N*0.66))
if K == "jet": flow((-2.25, 0, 0.6), 0.16, (0.7, 1, 1), P["vel"])
if K == "blast":
    rg = np.random.default_rng(6)
    for i in range(16):
        v = rg.normal(size=3); v[1] *= 0.5; v[2] = v[2]*0.8 + 0.35; v /= np.linalg.norm(v); r = rg.uniform(.10, .17); flow(tuple(np.array([0, 0, 1.15]) + v*0.16), r, vel=tuple(v*rg.uniform(7, 15)), stop=PRE + 3 + int(rg.integers(0, 3)), name="s%d" % i, tex=False)
t = time.time(); bpy.context.view_layer.objects.active = dom
with bpy.context.temp_override(scene=s, active_object=dom, object=dom, selected_objects=[dom]): bpy.ops.fluid.bake_all()
print("render bake %.0fs" % (time.time() - t)); fr = []
for f in range(PRE + 1, PRE + N + 1):
    pn = glob.glob(os.path.join(cache, "noise", "*%04d.vdb" % f)) or glob.glob(os.path.join(cache, "data", "*%04d.vdb" % f)); gs = {g.name: g for g in vdb.readAll(pn[0])[0]}
    if f == PRE + 1: print("render grids", {k: v.evalActiveVoxelDim() for k, v in gs.items()}, pn[0][-30:])
    g = next((v for k, v in gs.items() if k.startswith("flame")), None); q = NZ if (NZ and "noise" in pn[0]) else 1
    n = [int(round(R*v/max(P["size"])))*q for v in P["size"]]; a = np.zeros(n, F)
    if g is not None: g.copyToArray(a)
    fr.append((np.clip(a, 0, None)**1.0).sum(1).T[::-1]/q)
A = np.array(fr, F); np.savez_compressed(os.path.join(OUT, "sim_" + NAME + ".npz"), a=A); print("render frames", A.shape, "max %.2f mean %.3f" % (A.max(), A.mean())); shutil.rmtree(cache, ignore_errors=True)
