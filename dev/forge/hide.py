from sculpt import *
"""his skin, shared by the head, the hands and the shoulders; and the pit's light"""
def hide_material(name="hide", bump=1.0, pscale=1.0):
    mk = M(name); v = mk.coord(); n1 = mk.noise(v, 3.2*pscale, 8, .65, .6); n2 = mk.noise(v, 26*pscale, 8, .65); cr = mk.voro(v, 19*pscale); pt = mk.point(); _, red, soot, ck = mk.attr("coat")
    base = mk.mix(red, (0.115, 0.010, 0.010), (0.46, 0.030, 0.016)); base = mk.mix(mk.math('MULTIPLY', soot, mk.ramp(n1, [(0.35, 0.35), (0.65, 1.0)])), base, (0.018, 0.0065, 0.0075))
    base = mk.mix(1.0, base, mk.ramp(pt, [(0.41, 0.04), (0.49, 0.50), (0.56, 1.25)]), 'MULTIPLY')
    mk.set(Base_Color=base, Roughness=mk.ramp(n2, [(0.30, 0.26), (0.70, 0.52)]), Specular_IOR_Level=0.7, Subsurface_Weight=0.08, Subsurface_Radius=(0.10, 0.02, 0.01), Subsurface_Scale=0.25)
    bp = mk.bump(mk.ramp(cr, [(0.0, 0.0), (0.12, 1.0)]), 0.20*bump, 0.010/pscale); bp = mk.bump(n2, 0.55*bump, 0.020/pscale, bp); mk.set(Normal=bp); return mk
def horn_material(name="horn", light=1.0):
    mh = M(name); vh = mh.coord(); nh = mh.noise(vh, 5, 8, .6, .5)
    mh.set(Base_Color=mh.mix(1.0, mh.ramp(nh, [(0.3, (0.020*light, 0.012*light, 0.010*light)), (0.7, (0.13*light, 0.080*light, 0.055*light))]), mh.ramp(mh.point(), [(0.44, 0.12), (0.56, 1.0)]), 'MULTIPLY'), Roughness=0.34, Specular_IOR_Level=0.7, Normal=mh.bump(mh.noise(vh, 40, 4), 0.35, 0.01)); return mh
def talon_material(dark=(0.006, 0.004, 0.004), pale=(0.045, 0.026, 0.020)):
    mh = M("talon"); vh = mh.coord(); nh = mh.noise(vh, 8, 6, .6, .3); mh.set(Base_Color=mh.ramp(nh, [(0.3, dark), (0.75, pale)]), Roughness=0.16, Specular_IOR_Level=0.9, Coat_Weight=0.6, Coat_Roughness=0.08); return mh
def cracks(co):
    wx, wy, wz = co[:, 0] + 0.16*noise(co[:, 0]*3, co[:, 1]*3, co[:, 2]*3), co[:, 1] + 0.1*noise(co[:, 0]*3 + 5, co[:, 1]*3, co[:, 2]*3), co[:, 2] + 0.16*noise(co[:, 0]*3, co[:, 1]*3 + 8, co[:, 2]*3)
    return np.clip((ridged(wx*1.5, wy*1.5, wz*1.5, 5) - 0.70)/0.16, 0, 1)
def pit_light(k=1.0, z=0.0):
    area((0, -2.7, -3.5 + z), (0, -0.5, -0.3 + z), 1.5, 330*k, (1.0, 0.34, 0.11), "pit")
    area((-3.0, 1.5, -0.6 + z), (-0.7, 0.1, 0.1 + z), 1.2, 230*k, (1.0, 0.13, 0.035), "rimL"); area((3.0, 1.5, -0.6 + z), (0.7, 0.1, 0.1 + z), 1.2, 230*k, (1.0, 0.13, 0.035), "rimR")
    area((0, -3.4, 5.2 + z), (0, -0.4, 0.4 + z), 1.6, 48*k, (0.55, 0.42, 0.70), "cold")
def crack_pass(skins, scale=2.4):
    """everything black but the fire under his skin: a connected net of cracks, hotter where it is wider"""
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        k = M("k_" + ob.name); k.set(Base_Color=(0, 0, 0), Specular_IOR_Level=0.0)
        if ob in skins:
            v = k.coord(); wn = k.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = scale*1.6; wn.inputs['Detail'].default_value = 5; k.link(v, wn.inputs['Vector']); vm = k.n('ShaderNodeVectorMath', operation='SCALE'); k.link(wn.outputs['Color'], vm.inputs[0]); vm.inputs['Scale'].default_value = 0.55/scale*1.6; va = k.n('ShaderNodeVectorMath', operation='ADD'); k.link(v, va.inputs[0]); k.link(vm.outputs[0], va.inputs[1])
            c = k.math('MAXIMUM', k.ramp(k.voro(va.outputs[0], scale), [(0.0, 1.0), (0.022, 0.55), (0.055, 0.0)]), k.math('MULTIPLY', k.ramp(k.voro(va.outputs[0], scale*2.7), [(0.0, 1.0), (0.02, 0.4), (0.045, 0.0)]), 0.55))
            c = k.math('MULTIPLY', c, k.ramp(k.noise(v, scale*0.7, 3), [(0.34, 0.12), (0.62, 1.0)]))
            k.set(Emission_Color=k.ramp(c, [(0.0, (0, 0, 0)), (0.25, (0.55, 0.03, 0.0)), (0.65, (1.0, 0.26, 0.02)), (1.0, (1.0, 0.70, 0.22))]), Emission_Strength=1.6)
        k.on(ob)
