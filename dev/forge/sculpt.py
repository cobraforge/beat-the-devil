"""Sculpting by distance field in numpy, meshed with OpenVDB, rendered in Cycles.
Units: 1 = 100 of the game's logical px. x right, z up, -y toward the viewer."""
import bpy, sys, os, math, time
import numpy as np, openvdb as vdb
from concurrent.futures import ThreadPoolExecutor
F = np.float32
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
def args(): return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(name, d):
    for a in args():
        if a.startswith(name + "="): return type(d)(a.split("=", 1)[1]) if not isinstance(d, bool) else a.split("=")[1] == "1"
    return d

# ---- distance fields; P is a tuple of arrays (x, y, z)
def V(*a): return np.array(a, F)
def length(x, y, z): return np.sqrt(x*x + y*y + z*z)
def ell(P, c, r, rot=None):
    x, y, z = P[0]-c[0], P[1]-c[1], P[2]-c[2]
    if rot is not None:
        x, y, z = (rot[0][0]*x + rot[0][1]*y + rot[0][2]*z, rot[1][0]*x + rot[1][1]*y + rot[1][2]*z, rot[2][0]*x + rot[2][1]*y + rot[2][2]*z)
    k0 = length(x/r[0], y/r[1], z/r[2]); k1 = length(x/(r[0]*r[0]), y/(r[1]*r[1]), z/(r[2]*r[2]))
    return k0*(k0 - 1)/np.maximum(k1, 1e-6)
def cone(P, a, b, ra, rb):        # a capsule whose radius runs from ra to rb
    bx, by, bz = b[0]-a[0], b[1]-a[1], b[2]-a[2]; L2 = bx*bx + by*by + bz*bz + 1e-9
    x, y, z = P[0]-a[0], P[1]-a[1], P[2]-a[2]
    h = np.clip((x*bx + y*by + z*bz)/L2, 0, 1)
    return length(x - bx*h, y - by*h, z - bz*h) - (ra + (rb - ra)*h)
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0)/k
    return np.minimum(a, b) - h*h*k*0.25
def smax(a, b, k): return -smin(-a, -b, k)
def crom(pts, n):                 # Catmull-Rom through points (any dimension)
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    m = len(p) - 3
    for i in range(n + 1):
        t = i/n*m; k = min(int(t), m - 1); u = t - k; a, b, c, d = p[k:k+4]
        o.append(0.5*((2*b) + (-a + c)*u + (2*a - 5*b + 4*c - d)*u*u + (-a + 3*b - 3*c + d)*u**3))
    return np.array(o)
def tube(P, pts, n=10, k=0.02):   # pts: (x, y, z, r) control points, a smooth swept tube
    q = crom(pts, n); d = None
    for a, b in zip(q[:-1], q[1:]):
        c = cone(P, a[:3], b[:3], a[3], b[3]); d = c if d is None else (np.minimum(d, c) if k <= 0 else smin(d, c, k))
    return d
def rotx(P, c, a):                # points rotated about the x axis through c (y, z)
    y, z = P[1]-c[0], P[2]-c[1]; ca, sa = math.cos(a), math.sin(a)
    return (P[0], ca*y - sa*z + c[0], sa*y + ca*z + c[1])

# ---- smooth noise
_rng = np.random.default_rng(5); _perm = _rng.permutation(256).astype(np.int32); _grad = _rng.normal(size=(256, 3)).astype(F); _grad /= np.linalg.norm(_grad, axis=1, keepdims=True)
def noise(x, y, z):
    xi, yi, zi = np.floor(x), np.floor(y), np.floor(z); xf, yf, zf = x-xi, y-yi, z-zi
    X, Y, Z = xi.astype(np.int32) & 255, yi.astype(np.int32) & 255, zi.astype(np.int32) & 255
    u, v, w = xf*xf*xf*(xf*(xf*6-15)+10), yf*yf*yf*(yf*(yf*6-15)+10), zf*zf*zf*(zf*(zf*6-15)+10); r = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                g = _grad[_perm[(_perm[(_perm[(X+i) & 255] + Y+j) & 255] + Z+k) & 255]]
                n = g[..., 0]*(xf-i) + g[..., 1]*(yf-j) + g[..., 2]*(zf-k)
                r = r + n*(u if i else 1-u)*(v if j else 1-v)*(w if k else 1-w)
    return r*1.6
def fbm(x, y, z, o=4, gain=0.5):
    r, a, f = 0, 1.0, 1.0
    for _ in range(o): r = r + a*noise(x*f, y*f, z*f); a *= gain; f *= 2.03
    return r
def ridged(x, y, z, o=4):
    r, a, f = 0, 0.5, 1.0
    for _ in range(o): r = r + a*(1 - np.abs(noise(x*f, y*f, z*f))*1.6)**2; a *= 0.5; f *= 2.1
    return r

def mesh(name, sdf, lo, hi, res, detail=None, sym=False, slack=2.0):
    """the zero surface of sdf(P) in the box lo..hi at voxel size res; detail(co, no) -> per-vertex push along the normal"""
    t = time.time(); lo = np.array(lo, float); hi = np.array(hi, float); n = np.ceil((hi - lo)/res).astype(int) + 1; B = 16; bn = -(-n//B); n = bn*B
    if sym: bn[0] += bn[0] % 2; n = bn*B; lo[0] = -(n[0] - 1)/2*res                     # symmetric in x: work out one side
    ax = [(np.arange(n[i])*res + lo[i]).astype(F) for i in range(3)]; band = 3*res; vol = np.full(tuple(n), band, F)
    cc = [ax[i].reshape(-1, B).mean(1) for i in range(3)]; X, Y, Z = np.meshgrid(*cc, indexing='ij'); half = bn[0]//2 if sym else 0
    sl = np.array_split(np.arange(bn[0]), min(14, bn[0]))
    with ThreadPoolExecutor(14) as ex: cd = np.concatenate(list(ex.map(lambda i: sdf((X[i], Y[i], Z[i])), sl)))
    near = np.abs(cd) < B*res*0.87*slack + band; vol.reshape(bn[0], B, bn[1], B, bn[2], B)[:] = np.where(cd < 0, -band, band)[:, None, :, None, :, None]
    jobs = [i for i in np.argwhere(near) if i[0] >= half]; chunks = [jobs[i:i+24] for i in range(0, len(jobs), 24)]
    def work(ch):
        ch = np.array(ch); x = ax[0].reshape(-1, B)[ch[:, 0]][:, :, None, None]; y = ax[1].reshape(-1, B)[ch[:, 1]][:, None, :, None]; z = ax[2].reshape(-1, B)[ch[:, 2]][:, None, None, :]
        X, Y, Z = np.broadcast_arrays(x, y, z); r = np.clip(sdf((X, Y, Z)), -band, band)
        for (i, j, k), v in zip(ch, r): vol[i*B:i*B+B, j*B:j*B+B, k*B:k*B+B] = v
    with ThreadPoolExecutor(14) as ex: list(ex.map(work, chunks))
    if sym: vol[:n[0]//2] = vol[n[0]//2:][::-1]
    g = vdb.FloatGrid(background=band); g.copyFromArray(np.clip(vol, -band, band)); g.transform = vdb.createLinearTransform(res); g.gridClass = vdb.GridClass.LEVEL_SET
    co, q = g.convertToQuads(isovalue=0.0); co = co + lo
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co", co.astype(F).ravel())
    q = q[:, ::-1].astype(np.int32); me.loops.add(len(q)*4); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q))
    me.polygons.foreach_set("loop_start", np.arange(0, len(q)*4, 4, dtype=np.int32)); me.update(); me.validate()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if detail is not None:
        no = np.empty(len(co)*3, F); me.vertex_normals.foreach_get("vector", no); no = no.reshape(-1, 3); co = co.astype(F)
        ch = np.array_split(np.arange(len(co)), 28)
        with ThreadPoolExecutor(14) as ex: d = np.concatenate(list(ex.map(lambda ix: detail(co[ix], no[ix]), ch)))
        me.vertices.foreach_set("co", (co + no*d[:, None]).astype(F).ravel()); me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); me.update()
    print("mesh %s %s %.0fk verts %.1fs" % (name, n, len(co)/1000, time.time() - t)); return ob

def sweep(name, pts, nl, nr, prof=None, cap=True):
    """a tube mesh along (x,y,z,r) controls; prof(u, a) scales the radius along (u 0..1) and around (a 0..2pi)"""
    q = crom(pts, nl); c, r = q[:, :3], q[:, 3]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros_like(c); ref = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0]); N[0] = np.cross(T[0], ref); N[0] /= np.linalg.norm(N[0])
    for i in range(1, len(c)): v = N[i-1] - T[i]*np.dot(N[i-1], T[i]); N[i] = v/np.linalg.norm(v)
    B = np.cross(T, N); a = np.arange(nr)/nr*2*np.pi; u = np.linspace(0, 1, len(c)); U, A = np.meshgrid(u, a, indexing='ij'); k = prof(U, A) if prof else np.ones_like(U)
    co = c[:, None] + (r[:, None]*k)[..., None]*(np.cos(A)[..., None]*N[:, None] + np.sin(A)[..., None]*B[:, None]); co = co.reshape(-1, 3); fs = []
    for i in range(len(c)-1):
        for j in range(nr): fs.append((i*nr+j, i*nr+(j+1) % nr, (i+1)*nr+(j+1) % nr, (i+1)*nr+j))
    if cap: fs.append(tuple(range(nr))[::-1]); fs.append(tuple((len(c)-1)*nr + j for j in range(nr)))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in co], [], fs); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob
def paint(ob, name, fn):
    """a per-vertex colour (r, g, b) from fn(co, no), read in materials by attribute"""
    me = ob.data; n = len(me.vertices); co = np.empty(n*3, F); me.vertices.foreach_get("co", co); no = np.empty(n*3, F); me.vertex_normals.foreach_get("vector", no); co = co.reshape(-1, 3); no = no.reshape(-1, 3)
    ch = np.array_split(np.arange(n), 28)
    with ThreadPoolExecutor(14) as ex: c = np.concatenate(list(ex.map(lambda ix: np.stack(np.broadcast_arrays(*fn(co[ix], no[ix])), 1), ch)))
    a = me.attributes.new(name, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.concatenate([np.clip(c, 0, 1), np.ones((n, 1))], 1).astype(F).ravel())
def bump01(d, w): return np.exp(-np.square(np.maximum(d, 0)/w))
def mirrored(ob):
    m = bpy.data.objects.new(ob.name + "_m", ob.data); m.scale = (-1, 1, 1); bpy.context.collection.objects.link(m); return m

# ---- scene, light, camera
def scene(w, h, spp=64, transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = s.cycles; c.device = 'GPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.01
    try: c.denoising_use_gpu = True
    except Exception: pass
    c.max_bounces = 6; c.sample_clamp_indirect = 6; c.seed = 3
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = transparent; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; s.render.image_settings.color_depth = '16'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); return s
def camera(span_x, center, dist=14.0, pitch=0.0, y0=0.0):
    """a long lens that spans span_x units across the plane y=y0, centred on (x, z), looking up by pitch degrees"""
    cd = bpy.data.cameras.new("c"); ob = bpy.data.objects.new("c", cd); bpy.context.collection.objects.link(ob); a = math.radians(pitch)
    ob.location = (center[0], -dist*math.cos(a), center[1] - dist*math.sin(a)); ob.rotation_euler = (math.pi/2 + a, 0, 0); cd.sensor_fit = 'HORIZONTAL'; cd.angle = 2*math.atan(span_x/2/(dist + y0)); bpy.context.scene.camera = ob; return ob
def project(p):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    bpy.context.view_layer.update(); v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return round(v.x, 4), round(1 - v.y, 4)
def area(loc, target, size, power, color, name="a", sy=None):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE' if sy else 'DISK'; l.size = size
    if sy: l.size_y = sy
    l.energy = power; l.color = color; o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def point(loc, size, power, color, name="p"):
    l = bpy.data.lights.new(name, 'POINT'); l.shadow_soft_size = size; l.energy = power; l.color = color; o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o
def render(path):
    t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print("render %s %.1fs" % (os.path.basename(path), time.time() - t))

# ---- materials, as node helpers
class M:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree; self.b = self.t.nodes["Principled BSDF"]; self.out = self.t.nodes["Material Output"]
    def n(self, kind, **k):
        x = self.t.nodes.new(kind)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def link(self, a, b): self.t.links.new(a, b); return b
    def coord(self, scale=(1, 1, 1)):
        c = self.n('ShaderNodeTexCoord'); m = self.n('ShaderNodeMapping'); m.inputs['Scale'].default_value = scale; self.link(c.outputs['Object'], m.inputs['Vector']); return m.outputs['Vector']
    def noise(self, v, scale, detail=6, rough=0.55, dist=0.0):
        n = self.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; self.link(v, n.inputs['Vector']); return n.outputs[0]
    def voro(self, v, scale, feature='DISTANCE_TO_EDGE'):
        n = self.n('ShaderNodeTexVoronoi', feature=feature); n.inputs['Scale'].default_value = scale; self.link(v, n.inputs['Vector']); return n.outputs['Distance']
    def ramp(self, x, stops):
        r = self.n('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = c if isinstance(c, tuple) and len(c) == 4 else ((*c, 1) if isinstance(c, tuple) else (c, c, c, 1))
        self.link(x, r.inputs[0]); return r.outputs[0]
    def math(self, op, a, b=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.link(v, m.inputs[i])
        return m.outputs[0]
    def mix(self, f, a, b, mode='MIX'):
        m = self.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for s, v in ((m.inputs[0], f), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, (int, float)): s.default_value = v
            elif isinstance(v, tuple): s.default_value = (*v, 1)
            else: self.link(v, s)
        return m.outputs[2]
    def bump(self, h, strength, dist, prev=None):
        b = self.n('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; self.link(h, b.inputs['Height'])
        if prev is not None: self.link(prev, b.inputs['Normal'])
        return b.outputs[0]
    def attr(self, name):
        a = self.n('ShaderNodeAttribute'); a.attribute_name = name; q = self.n('ShaderNodeSeparateColor'); self.link(a.outputs['Color'], q.inputs[0]); return a.outputs['Color'], q.outputs[0], q.outputs[1], q.outputs[2]
    def point(self): return self.n('ShaderNodeNewGeometry').outputs['Pointiness']
    def set(self, **k):
        for a, v in k.items():
            s = self.b.inputs[a.replace('_', ' ')]
            if isinstance(v, (int, float)): s.default_value = v
            elif isinstance(v, tuple): s.default_value = (*v, 1) if len(v) == 3 and s.type == 'RGBA' else v
            else: self.link(v, s)
        return self
    def on(self, *obs):
        for o in obs: o.data.materials.clear(); o.data.materials.append(self.m)
        return self
