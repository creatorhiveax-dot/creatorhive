"""The Drawer: handmade-looking 3D stop motion, rendered with Blender (bpy) + Cycles.
  python scene.py still 2.5 10.0     -> stills/
  python scene.py anim A B           -> fr/00000.png ... pose A..B-1 (12 per second), resumable
Every pose is a pure function of its tick, so ranges can run in separate processes."""
import bpy, bmesh, math, os, sys, random
from math import sin, cos, pi, radians as rad
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cues import *
mode = sys.argv[1]; RX = int(os.environ.get('RX', 810)); SPP = int(os.environ.get('SPP', 40))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
cy.max_bounces = 2; cy.diffuse_bounces = 2; cy.use_light_tree = False; cy.glossy_bounces = 1; cy.transmission_bounces = 1; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
S.render.resolution_x = RX; S.render.resolution_y = RX * 16 // 9; S.render.use_persistent_data = True; S.render.image_settings.file_format = 'PNG'
if os.environ.get('TH'): S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ['TH'])
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
C = lambda v, a=0., b=1.: min(b, max(a, v))
P = lambda t, a, b: C((t - a) / (b - a))
E = lambda k: k * k * (3 - 2 * k)
EO = lambda k: 1 - (1 - k) ** 3
Lp = lambda a, b, k: a + (b - a) * k
def rnd(*k): return random.Random(hash(tuple(round(float(q), 4) for q in k))).random()
def hexc(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 3294.6 for i in (1, 3, 5)) + (1,)

# ---------- materials ----------
def mat(name, col, rough=.6, bump=.0, scale=8., stretch=None, var=.0, coat=0., sub=0., emit=0., trans=0., metal=0., dust=0., img=None, prints=0., dist=.02):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N.get('Principled BSDF')
    col = hexc(col) if isinstance(col, str) else col; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12; b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.12, .05, .03); b.inputs['Transmission Weight'].default_value = trans; b.inputs['Metallic'].default_value = metal
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = stretch or (1, 1, 1)
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], n.inputs['Vector']); src = None
    if img:
        i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(HERE, 'tex', img), check_existing=True); L.new(tc.outputs['UV'], i.inputs[0]); src = i.outputs[0]
    else:
        c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = col; src = c.outputs[0]
    if var:
        hv = N.new('ShaderNodeHueSaturation'); mr = N.new('ShaderNodeMapRange'); L.new(n.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1 - var; mr.inputs[4].default_value = 1 + var; L.new(mr.outputs[0], hv.inputs['Value']); L.new(src, hv.inputs['Color']); src = hv.outputs[0]
    if dust:
        g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], sp.inputs[0]); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14; n2.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], n2.inputs['Vector'])
        a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(sp.outputs[2], a.inputs[0]); a.inputs[1].default_value = .75; L.new(n2.outputs[0], a.inputs[2]); mr = N.new('ShaderNodeMapRange'); L.new(a.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .5; mr.inputs[2].default_value = 1.15; mr.inputs[4].default_value = dust
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); mx.inputs[7].default_value = hexc('#9C9484'); src = mx.outputs[2]
    L.new(src, b.inputs['Base Color'])
    if emit: L.new(src, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = dist; h = n.outputs[0]
        if prints:   # fingerprint ridges pressed into clay
            w = N.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.inputs['Scale'].default_value = 16; w.inputs['Distortion'].default_value = 5; w.inputs['Detail'].default_value = 1; L.new(tc.outputs['Object'], w.inputs['Vector']); mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; L.new(w.outputs[1], mm.inputs[0]); mm.inputs[1].default_value = prints; L.new(h, mm.inputs[2]); h = mm.outputs[0]
        L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    return m
clay = lambda n, c, **k: mat(n, c, rough=.55, bump=.55, scale=5, var=.06, prints=.05, dist=.05, **k)
felt = lambda n, c: mat(n, c, rough=.95, bump=.9, scale=70, var=.25, dist=.02)
M = dict(wood=mat('wood', '#7A4A2A', .55, .35, 3, (7, .5, 7), .38, dist=.03), woodb=mat('woodb', '#6E4226', .55, .35, 3, (.5, 7, 7), .3, dist=.03), lid=mat('lid', '#5C3820', .7, .4, 3, (7, .5, 7), .35, dist=.03), liner=mat('liner', '#ffffff', .85, .25, 40, img='liner.png', var=.08), black=felt('black', '#120E0D'), white=mat('eyew', '#F4F0E6', .25, coat=.8), pupil=mat('pupil', '#080706', .2, coat=1.), tongue=felt('tongue', '#B5473C'),
 jar=clay('jar', '#E9A987'), wax=mat('wax', '#FFF3DC', .4, .3, 6), wick=felt('wick', '#EDE3CF'), burnt=felt('burnt', '#2A211C'), candlelab=mat('cl', '#ffffff', .85, .3, 60, img='candle.png', var=.07),
 amber=mat('amber', '#5E2B0C', .12, coat=.7, dust=.75), serumlab=mat('sl', '#ffffff', .9, .35, 50, img='serum.png', var=.12, dust=.45), rubber=mat('rubber', '#1D1B1A', .6, .2, 30, dust=.9), barw=mat('bw', '#ffffff', .32, 1., 7, img='bar.png', coat=.35, dist=.09, dust=.25), foil=mat('foil', '#C9C4BA', .3, .8, 20, metal=.85, dist=.04),
 plug=clay('plug', '#EDEAE2'), metal=mat('metal', '#B9B4A8', .3, metal=1.), cord=mat('cord', '#E4E0D6', .5), card=mat('card', '#B98B5C', .9, .5, 60, (1, 1, 8), .1), cardin=mat('cardin', '#A87C50', .95, .45, 60, (8, 1, 1), .12), skin1=clay('skin1', '#E2A67E'), skin2=clay('skin2', '#9A5F3E'), nail=mat('nail', '#C93A54', .2, coat=1.), nail2=mat('nail2', '#F1B99A', .3, coat=.6), knit=mat('knit', '#34405E', .95, 1., 26, (1, 1, 3.4), .25, dist=.08), knito=mat('knito', '#E8741E', .95, 1., 20, (1, 1, 3.4), .22, dist=.08), hair=clay('hair', '#2B1A14'), blush=mat('blush', '#C4604A', .9), table=mat('table', '#C79A66', .5, .3, 3, (.6, 7, 7), .2, dist=.02), wall=mat('wall', '#8FA59A', .95, .35, 30, var=.06), plant=clay('plant', '#4C7A44'), pot=clay('pot', '#D6714A'), phone=mat('phone', '#161616', .3, coat=.6), tag=mat('tag', '#ffffff', .9, .3, 60, img='tag.png'), t_line=mat('t_line', '#ffffff', .9, .3, 60, img='line.png', var=.05), t_logo=mat('t_logo', '#ffffff', .85, .3, 60, img='logo.png', var=.05), t_url=mat('t_url', '#ffffff', .85, .3, 60, img='url.png', var=.05), rec=mat('rec', '#FF2418', emit=6.), flame=mat('flame', '#FF7A12', emit=3.2), flamei=mat('flamei', '#FFD27A', emit=5.), glowwin=mat('glowwin', '#BFD9F2', emit=2.4), cardwall=mat('cardwall', '#A77A4E', .95, .5, 60, (1, 1, 7), .12))
CROWD = [clay(f'cr{i}', c, dust=.55) for i, c in enumerate(['#4E7C8A', '#C9A13B', '#8A5A83', '#C4D0C0', '#B4543E', '#587A4C', '#D8B6A4', '#3F4C6B', '#C27B3C', '#9BB4BF'])]

# ---------- mesh helpers ----------
COL = {}
def coll(n):
    if n not in COL: COL[n] = bpy.data.collections.new(n); S.collection.children.link(COL[n])
    return COL[n]
CUR = ['drawer']
def obj(name, me, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), smooth=True):
    o = bpy.data.objects.new(name, me); coll(CUR[0]).objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = sc if hasattr(sc, '__len__') else (sc,) * 3
    if parent: o.parent = parent
    if m: me.materials.append(m)
    if smooth and me: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def empty(name, parent=None, loc=(0, 0, 0)): return obj(name, None, None, parent, loc)
def bm2(name, f):
    bm = bmesh.new(); f(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def wob(bm, a, f=2., seed=0):   # hand-shaped unevenness
    for v in bm.verts: v.co += noise.noise_vector(v.co * f + Vector((seed, seed * 2, 3))) * a
def sphere(name, r, m, wobble=0., seg=32, **k):
    def f(bm): bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); wobble and wob(bm, wobble, 1.6 / r, len(name))
    return obj(name, bm2(name, f), m, **k)
def lathe(name, prof, m, wobble=0., seg=56, **k):
    q = [Vector(p) for p in prof]; q = [q[0]] + q + [q[-1]]; pr = []
    for i in range(1, len(q) - 2):   # rounded profile, like something pressed by hand
        a, b, c, d = q[i - 1:i + 3]; pr += [.5 * ((2 * b) + (c - a) * u * .55 + (6 * (c - b) - .55 * (2 * (c - a) + (d - b))) * u ** 2 + (-4 * (c - b) + .55 * ((c - a) + (d - b))) * u ** 3) for u in (0, .25, .5, .75)]
    prof = [(max(.002, p.x), p.y) for p in pr + [q[-1]]]
    def f(bm):
        rings = [[bm.verts.new((r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z)) for i in range(seg)] for r, z in prof]
        for a, b in zip(rings, rings[1:]):
            for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); wobble and wob(bm, wobble, 2.2, len(name))
    return obj(name, bm2(name, f), m, **k)
def box(name, dx, dy, dz, m, bev=.03, seg=4, **k):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co.x *= dx; v.co.y *= dy; v.co.z *= dz
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=.5)
    return obj(name, bm2(name, f), m, **k)
def tube(name, pts, r, m, **k):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_endpoint_u = True; sp.order_u = 4; cu.materials.append(m); o = bpy.data.objects.new(name, cu); coll(CUR[0]).objects.link(o)
    for a, v in k.items(): setattr(o, {'loc': 'location', 'rot': 'rotation_euler'}.get(a, a), v)
    return o
def bend(u, z, r, off):   # point on the front (-y) of a cylinder of radius r; r=0 is flat
    return (u, -off, z) if not r else ((r + off) * sin(u / r), -(r + off) * cos(u / r), z)
def sheet(name, w, h, m, r=0., off=.0, nx=24, thick=.012, **k):   # printed paper, bent round a cylinder
    def f(bm):
        uv = bm.loops.layers.uv.new(); g = [[bm.verts.new(bend((i / nx - .5) * w, (j / 8 - .5) * h, r, off)) for i in range(nx + 1)] for j in range(9)]
        for j in range(8):
            for i in range(nx):
                fc = bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
                for l, (a, b) in zip(fc.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uv].uv = (a / nx, b / 8)
    return obj(name, bm2(name, f), m, **k)
def cutout(name, pts, m, r=0., off=.0, thick=.022, **k):   # felt shape cut from a sheet, stuck on the body
    def f(bm):
        n = len(pts); cx = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n
        fr = [bm.verts.new(bend(x, z, r, off + thick)) for x, z in pts]; bk = [bm.verts.new(bend(x, z, r, off - .01)) for x, z in pts]; band = n % 2 == 0 and abs(pts[0][0] - pts[-1][0]) < 1e-6
        if band:
            for i in range(n // 2 - 1): bm.faces.new((fr[i], fr[i + 1], fr[n - 2 - i], fr[n - 1 - i]))
        else:
            c = bm.verts.new(bend(cx, cz, r, off + thick * 1.15))
            for i in range(n): bm.faces.new((fr[i], fr[(i + 1) % n], c))
        for i in range(n): j = (i + 1) % n; bm.faces.new((bk[i], bk[j], fr[j], fr[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm2(name, f), m, smooth=False, **k)
def oval(w, h, n=28, seed=1, j=.05): return [(w * cos(2 * pi * i / n) * (1 + j * (rnd(seed, i) - .5)), h * sin(2 * pi * i / n) * (1 + j * (rnd(seed, i, 2) - .5))) for i in range(n)]
def strip(w, h, curve, n=12): return [(w * (i / n - .5) * 2, curve * (1 - ((i / n - .5) * 2) ** 2) - h) for i in range(n + 1)] + [(w * (i / n - .5) * 2, curve * (1 - ((i / n - .5) * 2) ** 2) + h) for i in range(n, -1, -1)]

# ---------- faces: googly eyes, felt mouths swapped by hand ----------
class Face:
    def __init__(s, root, z, r=0., gap=.17, er=.12, mz=-.2, mw=.15, off=.0, eyescale=(1, 1), lids=None, brow=True, brow_m=None):
        s.eyes = []; s.root = root; s.on = True; s.er = er; lids = lids or M['black']
        for i, sx in enumerate((-1, 1)):
            e = er * eyescale[i]; x, y, zz = bend(sx * gap, z, r, off); a = empty('eye', root, (x, y, zz)); a.rotation_euler = (0, 0, sx * gap / r if r else 0)
            w = sphere('ew', e, M['white'], parent=a, sc=(1, .42, 1)); p = sphere('ep', e * .56, M['pupil'], parent=a, sc=(1, .3, 1), seg=20)
            cl = cutout('ec', strip(e * 1.05, e * .13, -e * .45), lids, parent=a, off=.02); half = cutout('eh', [(e * 1.12 * cos(pi * q / 14), e * 1.12 * sin(pi * q / 14)) for q in range(15)], lids, parent=a, off=e * .42)
            br = cutout('br', strip(e * 1.05, e * .17, e * .25), brow_m or M['black'], parent=a, off=.03) if brow else None; s.eyes.append((a, w, p, cl, half, br, e))
        mr = r
        mk = lambda n, pts, m, th=.02: cutout(n, [(u, zz + z + mz) for u, zz in pts], m, r=mr, off=off, thick=th, parent=root)
        s.m = {'smile': [mk('m1', strip(mw, .022, -mw * .5), M['black'])], 'flat': [mk('m2', strip(mw * .75, .02, .0), M['black'])], 'sad': [mk('m3', strip(mw * .8, .022, mw * .42), M['black'])],
               'small': [mk('m4', oval(mw * .5, mw * .32), M['black'])], 'o': [mk('m5', oval(mw * .5, mw * .62), M['black'])],
               'open': [mk('m6', oval(mw * .95, mw * .62), M['black']), mk('m6t', [(u, zz - mw * .27) for u, zz in oval(mw * .5, mw * .22)], M['tongue'], .032)],
               'grin': [mk('m7', [(mw * 1.15 * cos(pi + pi * q / 16), mw * .85 * sin(pi + pi * q / 16)) for q in range(17)], M['black']), mk('m7t', [(u, zz - mw * .56) for u, zz in oval(mw * .5, mw * .2)], M['tongue'], .032)]}
    def pose(s, t, mouth='smile', look=(0, 0), lid=0, brow=0, browz=0, jig=1., wide=1.):
        if not s.on: return
        k = int(t * FPS)
        for i, (a, w, p, cl, half, br, e) in enumerate(s.eyes):
            shut = lid >= 1; w.hide_render = p.hide_render = shut; cl.hide_render = not shut; half.hide_render = shut or lid <= 0
            jx, jz = ((rnd(k, i, 5) - .5) * .05 * jig, (rnd(k, i, 6) - .5) * .05 * jig); q = Vector((C(look[0], -1, 1), C(look[1], -1, 1))); q = q / max(1, q.length); p.location = (e * (.4 * q.x + jx), -e * .36, e * (.4 * q.y + jz)); p.scale = (wide, .3, wide)
            half.location = (0, 0, e * (1 - 2 * lid) * .55)
            if br: br.location = (0, 0, e * (1.42 + browz) + (rnd(k // 2, i, 8) - .5) * .008); br.rotation_euler = (0, -brow * (1 if i == 0 else -1), 0)
        for n, os_ in s.m.items():
            for o in os_: o.hide_render = n != mouth

# ---------- cast ----------
class Char:
    def __init__(s, name, h): s.name = name; s.root = empty(name); s.body = empty(name + '_b', s.root); s.h = h; s.parts = []
    def place(s, x, y, z=0, turn=0, tx=0, ty=0, sq=1.):   # tx leans left/right, ty leans back/forth, sq squash
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, turn); s.body.rotation_euler = (ty, tx, 0); s.body.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    def show(s, on):
        s.face.on = on
        for o in s.root.children_recursive:
            if o.name[:2] != 'fl': o.hide_render = not on
def mk_candle():
    c = Char('candle', 1.); r = .47
    lathe('jar', [(r * .9, 0), (r * .99, .03), (r, .1), (r, .86), (r * 1.03, .93), (r * 1.0, .98), (r * .93, .97), (r * .92, .9)], M['jar'], .008, parent=c.body)
    lathe('waxt', [(r * .9, .84), (r * .9, .905), (r * .6, .895), (.05, .9)], M['wax'], .01, parent=c.body)
    c.wick = tube('wk', [(0, 0, .88), (0, 0, .98), (.02, 0, 1.06), (.05, .0, 1.13)], .02, M['wick'], parent=c.body); c.burnt = sphere('bt', .026, M['burnt'], parent=c.body, loc=(.05, 0, 1.13), seg=12)
    sheet('clab', 1.32, .7, M['candlelab'], r, .022, parent=c.body, loc=(0, 0, .46)); c.face = Face(c.body, .6, r, .165, .125, -.19, .1, .03, brow_m=M['wick'] if 0 else None)
    c.fl = lathe('fl', [(.005, 0), (.05, .03), (.075, .09), (.055, .17), (.02, .25), (.004, .3)], M['flame'], parent=c.body, loc=(.05, 0, 1.12), seg=20); c.fli = lathe('fli', [(.005, 0), (.03, .02), (.042, .06), (.02, .12), (.004, .16)], M['flamei'], parent=c.body, loc=(.05, -.05, 1.13), seg=16)
    ld = bpy.data.lights.new('fll', 'POINT'); ld.color = (1, .62, .28); ld.shadow_soft_size = .08; c.fll = obj('fll', None, parent=c.body, loc=(.05, 0, 1.36)); lo = bpy.data.objects.new('flight', ld); coll('drawer').objects.link(lo); lo.parent = c.fll; c.light = lo; ld.energy = 0; c.lit(0, 0); return c
def lit(s, on, t):
    for o in (s.fl, s.fli): o.hide_render = not on; o.scale = (1 + .12 * (rnd(int(t * FPS), 3) - .5), 1, on * (.9 + .35 * rnd(int(t * FPS), 4))); o.rotation_euler = (0, (rnd(int(t * FPS), 5) - .5) * .3, 0)
    s.light.data.energy = 26 * on * (.85 + .3 * rnd(int(t * FPS), 9)); s.light.hide_render = not on
Char.lit = lit
def mk_serum():
    c = Char('serum', 1.75); r = .37
    lathe('btl', [(r * .9, 0), (r, .05), (r, .98), (r * .9, 1.09), (r * .5, 1.17), (r * .46, 1.24)], M['amber'], .004, parent=c.body); lathe('col', [(.2, 1.2), (.21, 1.22), (.21, 1.38), (.19, 1.4)], M['rubber'], parent=c.body); lathe('bulb', [(.11, 1.38), (.13, 1.44), (.14, 1.6), (.1, 1.72), (.03, 1.77)], M['rubber'], .012, parent=c.body)
    sheet('slab', 1.18, .86, M['serumlab'], r, .014, parent=c.body, loc=(0, 0, .55)); c.face = Face(c.body, .74, r, .135, .105, -.2, .085, .022); return c
def mk_bar():
    c = Char('bar', 1.4); W, Ht = .82, 1.42
    def f(bm):
        uv = bm.loops.layers.uv.new(); nx, nz = 30, 46
        def pt(i, j, s_):
            u, v = i / nx * 2 - 1, j / nz * 2 - 1; q = (1 - abs(u) ** 3.2) ** .6 * (1 - abs(v) ** 7) ** .7; seal = abs(v) > .9; x = u * W / 2 * (1 - .05 * (1 - abs(v)) ** .5 + (.03 if seal else 0)); z = v * Ht / 2 + Ht / 2 + (.018 * (i % 2) * (1 if v > 0 else -1) if j in (0, nz) else 0)
            cr = noise.noise(Vector((u * 2.4, v * 3.4, s_ * 5.))) * .05 + .02 * abs(noise.noise(Vector((u * 7, v * 8, s_ * 3.)))); y = s_ * (.17 * q + (cr if not seal else 0) * q) + (.012 * sin(i * 1.7) if seal else 0); return bm.verts.new((x, y, z))
        for s_ in (-1, 1):
            g = [[pt(i, j, s_) for i in range(nx + 1)] for j in range(nz + 1)]
            for j in range(nz):
                for i in range(nx):
                    vs = (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]); fc = bm.faces.new(vs if s_ < 0 else vs[::-1])
                    for l in fc.loops:
                        idx = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)][vs.index(l.vert)]; l[uv].uv = (idx[0] / nx, idx[1] / nz)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    obj('wrap', bm2('wrap', f), M['barw'], c.body); box('seal1', W * 1.0, .02, .1, M['foil'], .005, parent=c.body, loc=(0, 0, Ht - .03)); c.face = Face(c.body, 1.02, 0, .17, .14, -.27, .14, .185, eyescale=(1.22, .85)); return c
def mk_plug():
    c = Char('plug', .8); box('pb', .72, .5, .72, M['plug'], .12, 6, parent=c.body, loc=(0, 0, .37))
    for x in (-.13, .13): box('pr', .07, .03, .26, M['metal'], .008, parent=c.body, loc=(x, 0, .85))
    tube('cd', [(.3, .1, .2), (.55, .1, .1), (.8, .3, .04), (.9, .8, .04), (.4, 1., .05), (.2, .7, .05), (.7, .5, .06), (1., .9, .05), (.7, 1.3, .05)], .035, M['cord'], parent=c.body); c.face = Face(c.body, .46, 0, .15, .11, -.2, .1, .255); return c
def mk_new():
    c = Char('new', 1.1); r = .3; lathe('lt', [(r * .95, 0), (r, .03), (r, .62), (r * .94, .65)], mat('ln', '#2C6E63', .3, .15, 6, coat=.6), .004, parent=c.body); lathe('lg', [(r * .8, .64), (r * .8, .82)], mat('lg', '#D9A84A', .25, metal=1.), parent=c.body); lathe('ls', [(r * .68, .8), (r * .68, 1.02), (r * .5, 1.16), (r * .2, 1.2)], clay('lst', '#C22F4A'), .01, parent=c.body); c.face = Face(c.body, .44, r, .115, .095, -.17, .075, .01); return c
def mk_crowd():
    spots = [(-1.75, 1.0), (-1.05, 1.75), (-.3, 1.55), (.5, 1.8), (1.3, 1.6), (1.95, 1.1), (-1.6, 1.98), (-.6, 2.1), (.1, 2.12), (.95, 2.15), (1.75, 2.0), (-2.15, 1.6)]; out = []
    for i, (x, y) in enumerate(spots):
        c = Char(f'c{i}', 1); m = CROWD[i % 10]; m2 = CROWD[(i * 3 + 4) % 10]; k = i % 6; h = .75 + .75 * rnd(i, 11) + (.35 if y > 1.9 else 0)
        if k == 0: r = .3; lathe('q', [(r * .5, 0), (r * .55, .22), (r, .27), (r * .98, h * .7), (r * 1.02, h)], m, .015, parent=c.body); fz, fr = h * .68, r
        elif k == 1: r = 0; box('q', .62, .4, h, m, .05, parent=c.body, loc=(0, 0, h / 2)); fz, fr = h * .66, 0
        elif k == 2: r = .34; lathe('q', [(r, 0), (r, h * .72), (r * .8, h * .8)], m, .012, parent=c.body); lathe('q2', [(r * .9, h * .78), (r * .92, h), (r * .8, h * 1.03)], m2, .01, parent=c.body); fz, fr = h * .5, r
        elif k == 3: r = .24; lathe('q', [(r, 0), (r, h * .95), (r * .4, h * 1.05), (r * .35, h * 1.25)], m, .012, parent=c.body); fz, fr = h * .7, r
        elif k == 4: r = .4; sphere('q', r, m, .05, parent=c.body, loc=(0, 0, r * .95)); h = .8; fz, fr = .45, r
        else: r = .33; lathe('q', [(r * .96, 0), (r, .04), (r, h * .9), (r * .85, h * .96)], m, .01, parent=c.body); tube('hd', [(r * .9, 0, h * .7), (r * 1.7, 0, h * .7), (r * 1.7, 0, h * .3), (r * .9, 0, h * .3)], .05, m, parent=c.body); fz, fr = h * .6, r
        c.face = Face(c.body, fz, fr, .11, .085 + .02 * rnd(i, 3), -.16, .07, .21 if k == 1 else .005, brow=False); c.x, c.y, c.z = x, y, (.72 if y > 1.9 else .3 if y > 1.5 else 0); c.turn = (rnd(i, 4) - .5) * .5 - x * .1; c.i = i; out.append(c)
    return out

# ---------- hands: clay, two poses each ----------
def blob_mesh(name, caps, m, vox=.035):
    def f(bm):
        for a, b, ra, rb in caps:
            a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / (min(ra, rb) * .35)))
            for i in range(n + 1): k = i / n; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=Lp(ra, rb, k), matrix=Matrix.Translation(a.lerp(b, k)))
    o = obj(name, bm2(name, f), None); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; s_ = o.modifiers.new('s', 'SMOOTH'); s_.iterations = 5; s_.factor = .5
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def mk_hand(name, skin, nail, knit):
    root = empty(name); out = {}
    for pose, op in (('open', 1.), ('grip', 0.)):
        caps = [((0, -.1, .0), (0, .22, .3), .27, .24), ((0, .2, .05), (0, .22, .5), .24, .2), ((0, .25, .4), (0, .3, 1.2), .2, .22)]; tips = []
        for i, x in enumerate((-.3, -.1, .1, .3)):
            ln = (.86, 1., .97, .78)[i]; sp = x * (1.25 if op else 1.0); a = (x * .85, -.18, -.02); b = (sp, -.5 - .24 * op, -.24 * ln); c = (sp, -.62 - .22 * op, -.62 * ln); d = (sp * .95, -.5 + -.12 * op, -.92 * ln); caps += [(a, b, .125, .115), (b, c, .112, .105), (c, d, .105, .09)]; tips.append((d, c))
        a, b, c = (.18, .2, -.02), (.12, .52 + .2 * op, -.28), (.05, .5 + .14 * op, -.62); caps += [(a, b, .14, .125), (b, c, .125, .105)]
        o = obj(name + pose, blob_mesh('h', caps, None), skin, root); out[pose] = [o]
        for (d, c_) in tips:
            v = (Vector(d) - Vector(c_)).normalized(); out[pose].append(sphere('nl', .07, nail, parent=root, loc=Vector(d) + Vector((0, -.062, .02)), sc=(1, .5, 1.25), seg=16))
    sl = lathe(name + 'sl', [(.3, .72), (.36, .76), (.36, .98), (.33, 1.02), (.4, 1.1), (.44, 1.8), (.5, 4.)], knit, .03, parent=root, loc=(0, .28, 0)); root['x'] = 1
    return root, out, sl

# ---------- sets ----------
def pbox(n, a, b, m, bev=.02): return box(n, b[0] - a[0], b[1] - a[1], b[2] - a[2], m, bev, 2, loc=[(p + q) / 2 for p, q in zip(a, b)])
def area(n, loc, look, e, size, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = size; l.color = col
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new(n, l); coll(CUR[0]).objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
DW, DB, DF, DH = 2.55, 2.75, -5.4, 2.7
CUR[0] = 'drawer'
fl = sheet('floor', 10.24, 10.24, M['liner'], nx=8); fl.rotation_euler = (-pi / 2, 0, 0); fl.location = (0, -1, 0)
for l in fl.data.uv_layers[0].data: l.uv = (l.uv[0] * 1.9 + .06, l.uv[1] * 1.9)
pbox('wl', (-DW - .2, DF, -.1), (-DW, DB, DH), M['wood']); pbox('wr', (DW, DF, -.1), (DW + .2, DB, DH), M['wood']); pbox('wb', (-DW - .2, DB, -.1), (DW + .2, DB + .2, DH), M['woodb']); pbox('wf', (-DW - .2, DF - .2, -.1), (DW + .2, DF, DH), M['wood'])
LID = pbox('lid', (-4, DF - .4, DH + .02), (4, DB + .5, DH + .3), M['lid'])
pbox('ow', (-14, 13, -6), (14, 13.2, 16), mat('ow', '#7E95A3', .95, var=.05)); pbox('oc', (-14, -8, 12), (14, 13, 12.2), M['wax'])
for a, b, m in (((-4.2, 12.7, 4.4), (-1.6, 12.95, 8.2), M['cardwall']), ((-3.9, 12.6, 4.7), (-1.9, 12.75, 7.9), M['wax']), ((.6, 12.2, 5.2), (4.6, 12.95, 5.4), M['wood']), ((1., 12.3, 5.4), (1.4, 12.8, 7.1), M['knito']), ((1.45, 12.3, 5.4), (1.8, 12.8, 6.8), M['barw']), ((1.85, 12.3, 5.4), (2.3, 12.8, 7.3), M['knit'])): pbox('od', a, b, m)
sphere('op', .75, M['plant'], .2, loc=(3.7, 12.4, 6.6)); area('ol', (-2, 4, 11), (0, 12, 5), 900, 3, (1, .9, .75))
SUN = area('sun', (.8, -2.6, 8.5), (0, .4, 0), 900, 3.2, (1, .93, .82)); RIM = area('crack', (0, DB - .25, DH - .12), (0, -.8, .6), 26, 4.6, (1, .72, .45), .12); FILL = area('fill', (-1.2, -4.6, 2.4), (0, .3, .7), 26, 1.6, (.55, .7, 1)); KEY = area('key', (1.9, -2.6, 2.5), (0, 0, .7), 26, .5, (1, .8, .58))
pbox('stp', (-2.5, 1.88, 0), (2.5, 2.7, .72), M['card'], .02); pbox('stp2', (-1.4, 1.42, 0), (1.7, 1.9, .3), M['knit'], .04)
candle, serum, bar, plug, new = mk_candle(), mk_serum(), mk_bar(), mk_plug(), mk_new(); crowd = mk_crowd(); H1 = mk_hand('hand1', M['skin1'], M['nail'], M['knit']); H2 = mk_hand('hand2', M['skin2'], M['nail2'], M['knito'])
DUST = [sphere(f'du{i}', .012 + .012 * rnd(i, 1), CROWD[3], seg=8) for i in range(46)]
# cardboard box interior (its opening is at the top; the creator looks in)
CUR[0] = 'box'
B = 1.25
for n, a, b in (('b0', (-B - .3, -5, -.3), (B + .3, B + .3, 0)), ('b1', (-B - .3, -5, -.2), (-B, B + .3, 3)), ('b2', (B, -5, -.2), (B + .3, B + .3, 3)), ('b3', (-B - .2, B, -.2), (B + .2, B + .3, 3))): pbox(n, a, b, M['cardin'], 0)
FL = [empty('f1', None, (-B, 0, 3)), empty('f2', None, (B, 0, 3))]; f1 = pbox('f1m', (0, -5, 0), (B, B, .07), M['cardin'], .01); f1.parent = FL[0]; f2 = pbox('f2m', (-B, -5, 0), (0, B, .07), M['cardin'], .01); f2.parent = FL[1]
BSUN = area('bsun', (-1.4, -2.2, 7.5), (0, 0, .5), 620, 2.6, (1, .95, .86)); BFILL = area('bf', (.8, -3.6, 1.8), (0, 0, .7), 34, .9, (.7, .8, 1)); pbox('ceil', (-9, -9, 11), (9, 9, 11.2), M['wall'])
CUR[0] = 'girl'
def mk_girl():
    g = empty('girl'); hd = empty('gh', g, (0, 0, 0)); g['z'] = 0
    sphere('head', 1., M['skin2'], .05, 48, parent=hd, sc=(.96, .9, 1.06)); sphere('nose', .15, M['skin2'], .01, parent=hd, loc=(0, -.93, -.1), sc=(1, .9, .85)); blo = []
    for sx in (-1, 1):
        sphere('ear', .2, M['skin2'], .02, parent=hd, loc=(sx * .95, .02, -.05), sc=(.5, .8, 1.1)); sphere('erg', .085, M['knito'], parent=hd, loc=(sx * 1.02, -.06, -.34)); sphere('chk', .19, M['blush'], parent=hd, loc=(sx * .5, -.75, -.3), sc=(1, .22, .7), rot=(0, 0, sx * .55))
    eyes = []
    for sx in (-1, 1): e = sphere('bead', .125, M['pupil'], parent=hd, loc=(sx * .34, -.83, .1), sc=(1, .6, 1.2)); s_ = cutout('gcl', strip(.15, .022, .07), M['hair'], parent=hd, loc=(sx * .34, -.86, .08), rot=(0, 0, sx * .38)); b_ = cutout('gbr', strip(.17, .03, .045), M['hair'], parent=hd, loc=(sx * .35, -.86, .4), rot=(-.35, 0, sx * .38)); eyes.append((e, s_, b_))
    ms = {'smile': cutout('gm1', strip(.2, .024, -.11), M['black'], parent=hd, loc=(0, -.86, -.4), rot=(.35, 0, 0)), 'o': cutout('gm2', oval(.085, .1), M['black'], parent=hd, loc=(0, -.86, -.45), rot=(.35, 0, 0))}
    caps = [((sx * .1, .25, .35), (sx * .15, .2, .3), .93, .93) for sx in (-1, 1)] + [((sx * .86, .12, .3), (sx * .9, .2, -.75), .28, .24) for sx in (-1, 1)] + [((-.1, -.55, .92), (.62, -.68, .5), .23, .16), ((-.1, -.55, .92), (-.66, -.62, .5), .24, .16), ((.3, -.3, 1.), (.82, -.4, .45), .22, .2), ((-.3, -.3, 1.), (-.84, -.4, .45), .22, .2)]
    obj('hr', blob_mesh('hr', caps, None, .05), M['hair'], hd); obj('bun', blob_mesh('bun', [((0, .25, 1.45), (.12, .3, 1.55), .42, .36), ((.2, .1, 1.4), (-.2, .2, 1.4), .3, .3)], None, .05), M['hair'], hd); lathe('sc', [(.36, 1.2), (.42, 1.24), (.36, 1.3)], M['knito'], .02, parent=hd, loc=(0, .22, 0))
    lathe('nk', [(.36, -1.3), (.34, -.7)], M['skin2'], parent=g, loc=(0, .12, 0)); lathe('swc', [(.5, -1.42), (.56, -1.36), (.55, -1.12), (.47, -1.08)], M['knito'], .03, parent=g, loc=(0, .12, 0)); obj('sw', blob_mesh('sw', [((0, .2, -1.9), (0, .2, -3.4), .82, 1.), ((-.7, .2, -1.85), (.7, .2, -1.85), .52, .52), ((-1.05, .15, -2.), (-1.25, -.3, -3.2), .42, .4), ((1.05, .15, -2.), (1.25, -.3, -3.2), .42, .4)], None, .06), M['knito'], g)
    def pose(t, mouth='smile', lid=0, tilt=(0, 0, 0)):
        for e, s_, b_ in eyes: e.hide_render = bool(lid); s_.hide_render = not lid
        for n, o in ms.items(): o.hide_render = n != mouth
        hd.rotation_euler = tilt
    g_ = g; return g_, pose
GIRL, gpose = mk_girl()
CUR[0] = 'room'
pbox('tb', (-7, -4, -.4), (7, 2.2, 0), M['table'], .06); pbox('rw', (-9, 6.5, -4), (9, 6.7, 12), M['wall']); pbox('win', (-4.6, 6.38, 1.6), (-1.2, 6.45, 8), M['glowwin'], 0)
for a, b in (((-4.75, 6.25, 1.45), (-1.05, 6.42, 1.65)), ((-4.75, 6.25, 7.9), (-1.05, 6.42, 8.1)), ((-4.75, 6.25, 1.45), (-4.55, 6.42, 8.1)), ((-1.25, 6.25, 1.45), (-1.05, 6.42, 8.1)), ((-2.97, 6.25, 1.6), (-2.83, 6.42, 8)), ((-4.7, 6.25, 4.7), (-1.1, 6.42, 4.84))): pbox('wf', a, b, M['wax'])
lathe('pt', [(.42, 0), (.58, .8), (.62, .86), (.52, .84)], M['pot'], .02, loc=(2.5, 1.2, 0))
for i in range(9): a = i * 2.4; tube('lf', [(2.5, 1.2, .8), (2.5 + .3 * cos(a), 1.2 + .3 * sin(a), 1.5 + .1 * i), (2.5 + .95 * cos(a), 1.2 + .8 * sin(a), 1.5 + .12 * i)], .07 + .02 * (i % 3), M['plant'])
obxb = empty('obx', None, (-1.95, .9, 0)); obxb.rotation_euler = (0, 0, .35)
for a, b in (((-.7, -.6, 0), (.7, -.53, 1.)), ((-.7, .53, 0), (.7, .6, 1.)), ((-.7, -.6, 0), (-.63, .6, 1.)), ((.63, -.6, 0), (.7, .6, 1.))): o = pbox('obp', a, b, M['card'], .01); o.parent = obxb
o = pbox('obf', (-.7, 0, 0), (.7, .55, .05), M['card'], .01); o.parent = obxb; o.location = (0, -.72, .84); o.rotation_euler = (-2.2, 0, 0); tg = sheet('tag', .95, .55, M['tag'], parent=obxb, loc=(0, -.62, .42))
PH = empty('ph', None, (-.76, -1.9, .0)); PH.scale = (.74,) * 3; box('phb', .98, .09, 1.95, M['phone'], .04, parent=PH, loc=(0, 0, 1.25)); PH.rotation_euler = (-.05, 0, -.2)
SCR = mat('scr', '#28303A', .3, img='screen.png' if os.path.exists(os.path.join(HERE, 'tex', 'screen.png')) else None, emit=1.1); sheet('scr', .9, 1.8, SCR, off=.05, parent=PH, loc=(0, 0, 1.25)); RECD = sphere('rec', .045, M['rec'], parent=PH, loc=(-.32, -.06, 2.02), sc=(1, .3, 1), seg=12)
for x, y in ((-.35, -.3), (.35, -.3), (0, .45)): tube('lg', [(0, 0, .45), (x * .5, y * .5, .22), (x, y, 0)], .035, M['phone'], parent=PH)
RSUN = area('rsun', (-5, -1.5, 7), (0, .5, .8), 620, 2.4, (1, .86, .68)); area('rfill', (4, -5, 4), (0, .5, 1.5), 170, 4, (.75, .85, 1)); area('rback', (2.5, 5, 6), (0, 1.5, 2.5), 160, 1.5, (1, .8, .6))
CUR[0] = 'card'
pbox('ct', (-7, -5, -.4), (7, 3, 0), M['table'], .05); pbox('cw', (-7, 1.6, -1), (7, 1.8, 12), M['cardwall'])
SG = [sheet('s1', 2.72, .82, M['t_line'], loc=(0, 1.5, 4.1)), sheet('s2', 2.95, .83, M['t_logo'], loc=(0, 1.42, 3.0)), sheet('s3', 1.75, .26, M['t_url'], loc=(0, 1.36, 2.32))]
for q in SG: md = q.modifiers.new('so', 'SOLIDIFY'); md.thickness = .035
area('ck', (-3.4, -3.2, 6.4), (0, 1, 2.6), 520, 1.1, (1, .87, .7)); area('cf', (3, -5, 3), (0, 1, 2), 90, 3, (.7, .82, 1))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; BG = W.node_tree.nodes['Background']

# ---------- camera ----------
cam = bpy.data.cameras.new('cam'); CAM = bpy.data.objects.new('cam', cam); S.collection.objects.link(CAM); S.camera = CAM; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.dof.use_dof = True
def shoot(loc, look, lens, fstop=2.8, focus=None, roll=0., t=0):
    k = int(t * FPS); j = lambda s_: (rnd(k, s_, 77) - .5) * .006
    CAM.location = Vector(loc) + Vector((j(1), 0, j(2))); d = Vector(look) - Vector(loc); q = d.to_track_quat('-Z', 'Y'); CAM.rotation_euler = q.to_euler(); CAM.rotation_euler.rotate_axis('Z', roll); cam.lens = lens; cam.dof.aperture_fstop = fstop; cam.dof.focus_distance = (Vector(focus or look) - CAM.location).length

# ---------- acting helpers ----------
def line_at(who, t):
    for a, b, w, tx in LINES:
        if w == who and a <= t < b: return (t - a) / (b - a), a, b, tx
def talk(who, t, rest='smile', wide=False):
    l = line_at(who, t)
    if not l: return rest
    k = int(t * FPS); q = rnd(int(l[1] * 10), k); n = len(l[3].split())
    if '...' == l[3][:3] and l[0] < .12: return rest
    return ['small', 'open', 'o', 'grin' if wide else 'open', 'small', 'flat'][int(q * 5.99)] if k % 3 != 2 or wide else 'small'
def bobz(who, t): return .035 * (int(t * FPS) % 4 < 2) if line_at(who, t) else 0
def tk(t, a=1., s_=0): k = int(t * FPS) // 2; return a * (rnd(k, s_, 21) - .5)   # tiny hand-placed wobble, held for two poses
def blink(t, *at): return 1 if any(a <= t < a + .17 for a in at) else 0
def crowd_pose(t, eyes_on, look=(0, 0), hop=0., mouth='flat', wide=1.):
    for c in crowd:
        on = eyes_on(c.i); j = hop * abs(sin(t * 9 + c.i * 1.3)) * .16; c.place(c.x, c.y, c.z + j, c.turn + tk(t, .05, c.i), tk(t, .04, c.i + 50) + hop * .12 * sin(t * 9 + c.i), 0, 1 - hop * .08 * (j < .03)); lk = look(c) if callable(look) else look
        c.face.pose(t, mouth if isinstance(mouth, str) else mouth(c), lk, 0 if on else 1, wide=wide)
        for _, o in ((0, x) for x in c.face.m[mouth if isinstance(mouth, str) else mouth(c)]): o.hide_render = not on
def hand(H, on, loc=(0, 0, 0), grip=False, rot=(0, 0, 0)):
    root, poses, sl = H; root.location = loc; root.rotation_euler = rot; sl.hide_render = not on
    for n, os_ in poses.items():
        for o in os_: o.hide_render = not on or (n == 'grip') != grip
def dust(t, t0, n=46):
    for i, d in enumerate(DUST):
        q = t - t0 - rnd(i, 2) * .35; on = 0 < q < 1.5 and i < n; d.hide_render = not on
        if on: d.location = (-1.6 + 3.2 * rnd(i, 3) + .1 * sin(q * 3 + i), -2.2 + 3.4 * rnd(i, 4), DH - .05 - q * (1.1 + rnd(i, 5)))
def lid(k): LID.location.y = (DF - .4 + DB + .5) / 2 + 8.4 * k    # 0 shut, 1 fully open (slides towards the back)
def use(*names):
    for n, c in COL.items(): c.hide_render = n not in names
def cast(**on):
    for n, c in (('candle', candle), ('serum', serum), ('bar', bar), ('plug', plug), ('new', new)): c.show(bool(on.get(n)))
    for c in crowd: c.show(bool(on.get('crowd')))
POS = dict(candle=(-.5, -.15), serum=(.5, .05), bar=(-1.28, .55), plug=(1.24, .5))

# ---------- the film ----------
def frame(t):
    sh, t0 = [s_ for s_ in SHOTS if s_[1] <= t + 1e-6][-1]; q = t - t0; use('drawer'); hand(H1, 0); hand(H2, 0); dust(-9, 0); BG.inputs[0].default_value = (.9, .82, .7, 1); BG.inputs[1].default_value = .6; candle.lit(0, t)
    f = .94 + .12 * rnd(int(t * FPS), 31); RIM.data.energy = 42 * f; KEY.data.energy = 78 * f; FILL.data.energy = 58; SUN.data.energy = 620
    steady = dict(candle=1, serum=1, bar=1, plug=1, crowd=1); C_, S_, B_, P_ = (POS[k] for k in ('candle', 'serum', 'bar', 'plug')); shut = lambda i: False; ev = EV
    def base(look=(0, 0), eyes=lambda i: True, hop=0, mouth='flat', wide=1.):
        serum.place(*S_, 0, .22 + tk(t, .03, 1), tk(t, .025, 2)); bar.place(*B_, 0, .3 + tk(t, .05, 3), tk(t, .05, 4)); plug.place(*P_, 0, -.3); candle.place(*C_, bobz('candle', t), 0, tk(t, .03, 5)); plug.face.pose(t, 'flat', (-.3, 0), .5, 0); serum.face.pose(t, talk('serum', t, 'flat'), look, .45, 0); bar.face.pose(t, talk('bar', t, 'smile'), look, 0, .1); candle.face.pose(t, talk('candle', t), look, 0, .1); crowd_pose(t, eyes, look, hop, mouth, wide)
    if sh in ('drop', 'loop'):
        L_, slam, hero = (ev['land'], ev['slam1'], candle) if sh == 'drop' else (ev['land2'] - 46.0, ev['slam3'] - 46.0, new); lp = sh == 'loop'; cast(**{hero.name: 1, 'serum': lp, 'bar': lp, 'plug': lp, 'crowd': 1}); base((0, 0), shut, mouth='flat'); 
        if lp: serum.face.pose(t, 'flat', (-.9, -.2), .5 if q > 1.1 else 1); bar.face.pose(t, 'grin' if q > 1.6 else 'smile', (.6, -.2), 0 if q > 1.3 else 1, .2); plug.face.pose(t, 'flat', lid=1)
        fall = P(q, L_ - .25, L_); z = (1.5 - .5 * E(P(q, 0, L_ - .25))) * (1 - fall ** 2) if q < L_ else .22 * abs(sin(P(q, L_, L_ + .35) * pi)) * (q < L_ + .35); sq = .8 if L_ <= q < L_ + .09 else 1.06 if L_ + .09 <= q < L_ + .25 else 1; x, y = (-.42 if lp else -.05), -.35
        said = LINES[0][0] if not lp else LINES[-1][0]; hero.place(x, y, z + bobz(hero.name, t), .25 * (1 - P(q, 0, L_)) + tk(t, .04, 1), (.18 * sin(q * 11) * (1 - P(q, L_, L_ + .7)) if q > L_ else -.08), 0, sq)
        awake = q > L_ + .3; hero.face.pose(t, talk(hero.name, t, 'o' if q < L_ else 'smile'), (0, .6) if q < L_ + .3 else ((.7, .5) if q < slam else (0, .1)), blink(t, slam + t0 + .02, said + .9), .15, .3)
        if q < 1.35: up = E(P(q, L_ - .2, 1.3)); hand(H1, 1, (x + .02, y + .0, z + 1.05 + up * 3.4 if q < L_ - .25 else 2.05 + up * 3.4), q < L_ - .25, (0, 0, -1.25))
        op = 1 - P(q, slam - .22, slam) ** 2; lid(op); dust(t, t0 + slam); s_ = .05 * max(0, 1 - (q - slam) * 4) * (q > slam) * (1 if int(t * FPS) % 2 else -1)
        shoot((0, -5.1, 1.0 + s_), (0, 0, .82 + s_), Lp(41, 50, E(P(q, slam, 4))), 3.2, (0, -.6, .7), t=t)
        if lp: KEY.data.energy *= .8
    elif sh == 'eyes':
        cast(**steady); lid(0); n = lambda i: q > .95 + .075 * i; base((-.1, -.15), n); serum.face.pose(t, talk('serum', t, 'flat'), (-.75, -.35), 1 if q < .45 else blink(t, 6.9) or .45, 0); bar.face.pose(t, 'smile' if q > 1.05 else 'flat', (.6, -.2), 0 if q > .9 else 1, .2); plug.face.pose(t, 'flat', (-.6, 0), .5 if q > 1.2 else 1)
        candle.place(*C_, 0, Lp(0, .5, E(P(q, .5, 1.)))+tk(t, .05), 0, .12 * E(P(q, 1., 1.3)), .97); candle.face.pose(t, 'smile' if q < 1. else 'o', (.2, .1) if q < .55 else (.9, .4) if q < 1.1 else (-.8, .3) if q < 1.5 else (.9, .3), blink(t, 4.3), .3 * P(q, .9, 1.1), .5)
        shoot((0, -5.2, 1.15), (0, .6, 1.02), Lp(44, 33, E(P(q, .7, 1.9))), 4.5, (0, .1, .8), t=t); g_ = Lp(.16, 1, E(P(q, 1.2, 2.2))); FILL.data.energy = Lp(30, 70, g_); KEY.data.energy *= g_; RIM.data.energy *= Lp(.35, 1, g_)
    elif sh == 'friday':
        cast(**steady); lid(0); base((-.6, -.1)); candle.place(*C_, bobz('candle', t), .1, .07 * sin(int(q * 6)) + tk(t, .04), 0); candle.face.pose(t, talk('candle', t, 'smile', True), (.7, .35) if q < 1.2 else (0, .1), blink(t, 8.3), .22, .35); serum.face.pose(t, 'flat', (-.8, -.4), .55)
        shoot((-.35, -3.4, .85), (-.4, 0, .66), 47 + q * 1.4, 2.4, (-.5, -.6, .7), t=t)
    elif sh in ('bar1', 'bar2', 'bar3'):
        cast(**steady); lid(0); base((0, 0)); candle.place(.35, .5, 0, .3); candle.face.pose(t, 'o', (-.9, .3), 0, .3, .4); x, y = B_; mad = sh == 'bar1'; bar.place(x, y, bobz('bar', t) * (2 if mad else 1), .3 + tk(t, .16 if mad else .05), tk(t, .3, 9) if mad else .05 * sin(q * 2), 0, 1 + tk(t, .1, 8) * mad)
        if mad: bar.face.pose(t, talk('bar', t, 'grin', True), (tk(t, 1.6, 3), tk(t, 1.2, 4)), 0, .45, .3, jig=3)
        elif sh == 'bar2': bar.face.pose(t, talk('bar', t, 'smile'), (.1, 0), blink(t, 18.8, 19.7), .1, .2)
        else: bar.face.pose(t, 'smile' if q < .35 else 'flat' if q < .6 else 'sad', (.3, .1) if q < .3 else (0, -.9), blink(t, 22.35), Lp(.1, .42, P(q, .3, .6)), .1); bar.place(x, y, 0, .3, .04, 0, 1 - .07 * E(P(q, .4, .9)))
        KEY.location = (.5, -2.6, 2.4); shoot((x + .3, y - 3.5, .95), (x + .08, y, .84), (44 if mad else 40) + q * (3 if mad else 1.5), 2.4, (x, y - .3, 1.), roll=.05 * sin(q * 5) if mad else 0, t=t)
    elif sh == 'two':
        cast(**steady); lid(0); base((-.3, 0)); candle.place(*C_, bobz('candle', t), .45, tk(t, .04), 0); candle.face.pose(t, talk('candle', t, 'smile' if t < 15.8 else 'flat' if t < 17 else 'sad'), (.75, .45), blink(t, 13.3, 15.8), .2 + .15 * P(t, 16, 17), .4)
        lean = E(P(t, 16., 16.5)); serum.place(*S_, bobz('serum', t) * .6, -.45, -.1 * lean + tk(t, .02), 0); serum.face.pose(t, talk('serum', t, 'flat'), (-.75, -.35) if t < 15.7 or t > 16.5 else (.3, .8), blink(t, 12.5, 14.8, 16.4) or .45, -.05); shoot((0, -4.7, 1.0), (.02, 0, .84), 50 + q * .9, 3.2, (0, -.4, .8), t=t)
    elif sh == 'last':
        cast(**steady); lid(0); base((-.5, 0)); x, y = S_; serum.place(x, y, 0, -.15, .06 + tk(t, .02), 0); serum.face.pose(t, talk('serum', t, 'flat'), (-.9, 0) if q < .5 or q > 1.4 else (.1, -.1), blink(t, 20.75) or .5, -.1); candle.face.pose(t, 'o', (.8, .4), 0, .3, .4); shoot((x - .45, -3.5, 1.25), (x - .1, 0, 1.02), 46 + q * 2, 2.2, (x, -.35, .8), t=t)
    elif sh == 'steps':
        cast(**steady); up = E(P(t, 24.9, 25.25)); grabbed = t >= ev['grab']; exc = 25.2 < t < 28.6; lid(P(t, 24.9, 25.3) - P(t, 29.0, 29.2) ** 2 if t < 29.2 else 0); shake = sum(max(0, 1 - (t - s_) * 5) for s_ in ev['steps'] + [ev['slam2']] if t >= s_) * .035 * (1 if int(t * FPS) % 2 else -1)
        for s_ in ev['steps'] + [ev['slam2']]:
            if s_ <= t < s_ + 1.4: dust(t, s_, 20 if s_ < 29 else 46)
        hx, hy = (Lp(B_[0] + .1, C_[0], E(P(t, 26.4, 26.8))) if t < 27.1 else Lp(C_[0], P_[0], E(P(t, 27.1, 27.6)))), Lp(-.1, P_[1], E(P(t, 27.1, 27.6))); hz = 4.6 - 1.55 * E(P(t, 25.8, 26.3)) - 1.55 * E(P(t, 27.55, 27.85)) + 5 * P(t, 28.0, 28.7) ** 1.5; look = lambda c: (C((hx - c.x) * .7, -1, 1), .75) if exc and t > 25.8 else (0, .8 if t > 23.05 else 0)
        base((0, .9), hop=.0 if not exc or t > 27.8 else .8, mouth='o' if t < 25 else 'smile' if t < 27.9 else 'sad', wide=1.12)
        if t >= 29.3: crowd_pose(t, lambda i: t < 29.5 + .05 * i or i % 3 == 0, (0, -.6), 0, 'sad')
        lk = lambda p: (C((hx - p[0]) * .8, -1, 1), .8) if exc and t > 25.8 else (0, .9)
        dark = t >= 29.2; bh = abs(sin(t * 10)) * .3 if 25.4 < t < 27.6 else 0; bar.place(*B_, bh, .2, tk(t, .2, 3) * (bh > 0), 0, 1.04 if bh > .1 else .97); bar.face.pose(t, talk('bar', t, 'grin' if exc and t < 27.9 else 'o' if t < 25 else 'sad' if t > 28 else 'smile', t < 28), lk(B_) if not dark else (.85, -.1), blink(t, 29.6), .3 if t < 27.9 else .42, .5)
        serum.place(*S_, 0, .1 if not dark else -.2, tk(t, .02)); serum.face.pose(t, talk('serum', t, 'flat'), (-.6, -.3) if t < 24.5 else lk(S_) if t < 28 else (-.9, -.1), .45, 0); candle.place(*C_, .12 * abs(sin(t * 8)) if 25.6 < t < 27.4 else 0, .1, tk(t, .04)); candle.face.pose(t, 'o' if t < 25.1 or 27.2 < t < 29 else 'smile' if t < 27.2 else 'sad', lk(C_) if not dark else (-.6, .2), blink(t, 24.7), .3, .5)
        plug.show(t < 28.75); plug.place(*P_, max(0, hz - 1.5) if grabbed and t > 27.95 else 0, -.3); plug.face.pose(t, 'smile' if t > 27.6 else 'flat', (-.7, 0), .5, 0)
        if 25.75 < t < 28.8: hand(H1, 1, (hx, hy, hz), grabbed, (0, 0, -1.1)); 
        kz = P(t, 29.3, 31.); shoot((Lp(-.12, -.45, E(kz)), -5.1, 1.05 + shake), (Lp(-.12, -.6, E(kz)), .3, 1.05 + shake), Lp(36.5, 48, E(kz)), 4, (0, .1, .9), t=t)
    elif sh == 'open2':
        cast(candle=1, serum=1, bar=1, crowd=1); lid(P(t, 31.9, 32.25)); g2 = ev['grab2']; L2 = ev['lift2']; lift = 4.6 * P(t, L2, L2 + .75) ** 1.6; hz = 5 - 3.35 * E(P(t, 32.35, g2)); base((0, .8), mouth=lambda c: 'o' if t < 34 else 'smile'); held = t >= g2
        candle.place(C_[0], C_[1], lift + (.05 if held else 0), .15, .1 * sin(q * 7) * P(t, L2, L2 + .2) + tk(t, .03), 0); candle.face.pose(t, talk('candle', t, 'o' if t < 34 else 'smile'), (0, 1) if t < 33.1 else (.8, .4) if t < L2 else (.8, -.6), blink(t, 33.15, 34.9), .35, .5)
        hand(H2, t > 32.2, (C_[0] + .02, C_[1], (hz if not held else 1.65) + lift - (.05 if not held else 0)), held, (0, 0, -1.25)); serum.place(*S_, 0, -.35, -.05 * P(t, 34.2, 34.5)); serum.face.pose(t, talk('serum', t, 'flat' if t < 35.4 else 'smile'), (-.85, -.3) if t < L2 else (-.7, C(lift, 0, 1)), blink(t, 34.1) or .35, .1); bar.place(*B_, .1 * abs(sin(t * 9)) * (t > 33), .5, tk(t, .06)); bar.face.pose(t, 'o' if t < 34 else 'grin', (.8, .3 + .6 * P(lift, 0, 1)), 0, .3, .4)
        shoot((0, -4.9, 1.05), (-.05, 0, 1.02), 44 + q * .8, 3.4, (0, -.3, .8), t=t)
    elif sh == 'box':
        use('drawer', 'box', 'girl'); cast(candle=1); 
        for n in ('sun', 'crack', 'fill', 'key', 'lid', 'floor', 'wl', 'wr', 'wb', 'wf.001'): pass
        for o in DRAWERSET: o.hide_render = True
        o1 = E(P(t, 37.8, 38.05)); o2 = E(P(t, 37.95, 38.25)); FL[0].rotation_euler = (0, -2.1 * o1, 0); FL[1].rotation_euler = (0, 2.1 * o2, 0); op = max(o1, o2); BSUN.data.energy = 620; BG.inputs[1].default_value = .8
        candle.place(0, .25, 0, 0, (tk(t, .05) if t < 37.8 else 0), -.12 * op, .94 if t < 37.8 else 1.03); candle.face.pose(t, talk('candle', t, 'sad' if t < 37.8 else 'o' if t < 38.7 else 'smile'), (0, -.5) if t < 36.6 else (.2, 0) if t < 37.75 else (0, 1), blink(t, 36.35, 38.6), .45 if t < 37.8 else .3, .2 if t < 37.8 else .5)
        k = E(P(t, 38.0, 38.6)); GIRL.location = (.05, 1.5 + 1.2 * (1 - k), 4.62 + 1.5 * (1 - k)); GIRL.rotation_euler = (.95, 0, 0); gpose(t, 'o' if t < 38.7 else 'smile', blink(t, 39.15), (tk(t, .02), .1 * E(P(t, 38.7, 39.)), 0)); m = E(P(t, 37.6, 38.2)); shoot((0, -3.6, Lp(1.0, .62, m)), (0, .2, Lp(.75, 1.75, m)), Lp(40, 25.5, m), 5, (0, 0, .7), t=t)
    elif sh == 'room':
        use('drawer', 'room', 'girl'); cast(candle=1)
        for o in DRAWERSET: o.hide_render = True
        on = EO(P(t, 40.6, 40.9)); candle.place(.35, -.2, bobz('candle', t) * .5, -.1, tk(t, .03), 0); candle.lit(on, t); candle.face.pose(t, talk('candle', t, 'smile'), (.2, .9) if t < 40.6 else (0, .1), blink(t, 40.55, 42.0), .3, .4); BG.inputs[1].default_value = .35
        k = E(P(t, 39.6, 40.3)); GIRL.location = (.55, 2.35, 3.2 - .3 * k); GIRL.rotation_euler = (.12, 0, 0); gpose(t, 'smile' if t > 40.0 else 'o', blink(t, 40.35, 41.7), (.3 + tk(t, .015), .12 * sin(q * 1.4), 0)); RECD.hide_render = int(t * 2) % 2 == 1; candle.light.data.energy *= 1.4
        shoot((-.25, -6.2, 1.75), (.12, 0, 1.62), 40 + q * .9, 2.6, (.35, -.7, .7), t=t)
    elif sh == 'card':
        use('drawer', 'card'); cast(candle=1); BG.inputs[1].default_value = .25
        for o in DRAWERSET: o.hide_render = True
        candle.place(0, -.4, .08 * abs(sin(q * 5)) * (q < 1.2), 0, .1 * sin(q * 4) * (q < 1.6), 0); candle.lit(1, t); candle.face.pose(t, 'grin' if .3 < q < 1.8 else 'smile', (0, .7) if q < 1.7 else (0, 0), blink(t, 44.6), .3, .4)
        for i, o in enumerate(SG): k = EO(P(q, .1 + i * .35, .3 + i * .35)); o.hide_render = k <= 0; o.location.y = (1.5, 1.42, 1.36)[i] - 1.2 * (1 - k); o.rotation_euler = (0, (.03, -.022, .03)[i] + (1 - k) * .25, 0)
        shoot((0, -7.6, 2.3), (0, .8, 2.12), 50 + q * .5, 5, (0, .9, 2.8), t=t)
    if sh not in ('box', 'room', 'card'):
        for o in DRAWERSET: o.hide_render = False
    KEY.location = (.5, -2.6, 2.4) if sh.startswith('bar') else (1.9, -2.6, 2.5)
DRAWERSET = [LID, SUN, RIM, FILL, KEY, fl] + [o for o in COL['drawer'].objects if o.name.split('.')[0] in ('wl', 'wr', 'wb', 'stp', 'stp2') or o.name == 'wf']
import time
def phone_view(path):
    frame(42.5); PHO = [o for o in PH.children_recursive]; [setattr(o, 'hide_render', True) for o in PHO]; shoot((-.5, -2.6, 1.0), (.36, 0, .95), 30, 5); S.render.resolution_x, S.render.resolution_y = 450, 900; S.render.filepath = path; bpy.ops.render.render(write_still=True)
def render(t, path):
    a = time.time(); frame(t); b = time.time(); S.render.filepath = path; bpy.ops.render.render(write_still=True); print('TIME', round(t, 2), round(b - a, 2), round(time.time() - b, 1), flush=True)
if __name__ == '__main__' and mode != 'none':
    if mode == 'phone': phone_view(os.path.join(HERE, 'tex', 'screen.png'))
    elif mode == 'still':
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for a in sys.argv[2:]: render(float(a), os.path.join(HERE, 'stills', f'{float(a):05.2f}.png'))
    else:
        os.makedirs(os.path.join(HERE, os.environ.get('FR', 'fr')), exist_ok=True)
        for k in range(int(sys.argv[2]), int(sys.argv[3])):
            f = os.path.join(HERE, os.environ.get('FR', 'fr'), f'{k:05d}.png')
            if not os.path.exists(f): render((k + .01) / FPS, f + '.tmp.png'); os.replace(f + '.tmp.png', f)
