"""Studio renders: python3 render.py <view> [out] [w] [h] [samples]"""
import bpy, sys, os
from mathutils import Vector
from math import radians
HERE = os.path.dirname(os.path.abspath(__file__)); v = sys.argv[1]; out = sys.argv[2]; W, H, SPP = [int(x) for x in (sys.argv[3:6] or (1920, 1080, 96))]
bpy.ops.wm.open_mainfile(filepath=f'{HERE}/f16.blend'); S = bpy.context.scene
#        camera (X right, Y forward, Z up), target, lens, frame, floor, afterburner
V = {'front': ((-13.5, 18.5, 3.9), (.35, 1.25, -.05), 52, 1, 1, 0), 'rear': ((13.5, -16.5, 4.6), (0, -.9, .1), 52, 140, 0, 1), 'side': ((-34, 1.0, .9), (0, 1.0, .55), 66, 1, 1, 0), 'top': ((0, 1.0, 34), (0, 1.0, 0), 60, 140, 0, 0), 'bottom': ((-10.5, 12.5, -12), (.1, 1.6, -.1), 39, 140, 0, 0), 'cockpit': ((-3.1, 8.6, 2.55), (0, 4.5, .62), 62, 1, 1, 0),
     'chine': ((-3.2, 5.2, 1.3), (-.8, 2.9, 0), 50, 1, 1, 0), 'tail': ((-3.2, -8.2, 1.6), (-.7, -4.7, 0), 50, 1, 1, 0), 'nosedoor': ((-1.2, 5.2, -4.2), (0, 3.1, -1), 60, 140, 0, 0), 'lip': ((-1.6, 8.5, -.9), (0, 4.4, -.7), 50, 1, 1, 0), 'nosegear': ((-2.2, 5.4, -1.2), (0, 3.4, -1.3), 60, 1, 1, 0), 'maingear': ((-3.4, 1.8, -1.35), (-.7, -.3, -1.2), 60, 1, 1, 0),
     'nozzle': ((2.6, -9.6, 1.4), (0, -4.9, .15), 60, 1, 1, 0), 'gear': ((-5.2, 3.4, -1.1), (-.35, .3, -1.05), 42, 1, 1, 0), 'pit': ((0, 4.40+.35, 1.02), (0, 6.2, .52), 17, 1, 1, 0), 'belly': ((-3.5, 4.5, -5.5), (0, .8, -.8), 42, 140, 0, 0), 'gearbay': ((-3.2, 5.2, -1.75), (0, 1.0, -.95), 34, 1, 0, 0), 'wing': ((-7.5, -4.5, 2.4), (-2.6, -.8, 0), 55, 140, 0, 0), 'pilot': ((-1.9, 6.6, 1.5), (0, 4.7, .75), 60, 1, 0, 0)}[v]
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); cam.location = V[0]; d = Vector(V[1])-Vector(V[0]); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler() if v != 'top' else (0, 0, radians(90)); cam.data.lens = V[2]; cam.data.clip_start = .02; S.camera = cam
if v == 'top': cam.data.lens = 62
S.frame_set(V[3])
if v == 'pit':
    for o in bpy.data.objects:
        if o.name.startswith('Pilot'): o.hide_render = True
if V[5]:
    bpy.data.objects['Afterburner'].hide_render = False
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.shape_keys: o.data.shape_keys.key_blocks['Open'].value = 1
    l = bpy.data.objects.new('ab', bpy.data.lights.new('ab', 'POINT')); l.data.energy = 260; l.data.color = (1, .55, .28); l.data.shadow_soft_size = .3; l.location = (0, -4.6, .02); S.collection.objects.link(l)
def mat(n, c, r): m = bpy.data.materials.new(n); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
if V[4]:  # seamless cyclorama
    from math import sin, cos, pi
    pr = [(-60, 0)]+[(30+14*sin(t), 14-14*cos(t)) for t in [i/16*pi/2 for i in range(17)]]+[(44, 60)]; dr = Vector((d.x, d.y, 0)).normalized(); sd = Vector((-dr.y, dr.x, 0)); P = []; F = []
    for a, z in pr: P += [tuple(dr*a+sd*k+Vector((0, 0, z-1.921))) for k in (-120, 120)]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pr)-1)]; me = bpy.data.meshes.new('cyc'); me.from_pydata(P, [], F); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(mat('cyc', (.40, .41, .42), .75)); S.collection.objects.link(bpy.data.objects.new('cyc', me))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements; e[0].color = (.20, .205, .21, 1); e[1].color = (.62, .64, .67, 1); bg.inputs[1].default_value = .55 if not V[5] else .40
def area(loc, tgt, size, en, col=(1, 1, 1)): l = bpy.data.lights.new('a', 'AREA'); l.energy = en; l.size = size; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
k = -1 if v in ('front', 'side', 'cockpit', 'gear', 'pilot', 'bottom', 'belly', 'gearbay', 'wing') else 1; g = .75 if V[5] else 1
area((k*9, 9, 14), (0, 0, 0), 7, 3600*g, (1, .97, .93)); area((-k*14, 2, 7), (0, 0, 0), 9, 1100*g, (.90, .95, 1)); area((0, -16, 9), (0, -2, 0), 8, 1700*g)
if v in ('bottom', 'belly', 'gearbay'): area((k*8, 8, -14), (0, 0, 0), 9, 2300); area((-k*10, -8, -8), (0, 0, 0), 7, 700)
R = S.render; R.engine = 'CYCLES'; R.resolution_x, R.resolution_y = W, H; R.filepath = out; c = S.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 9; c.transparent_max_bounces = 12; c.transmission_bounces = 9; c.caustics_reflective = c.caustics_refractive = False; c.volume_step_rate = .6 if hasattr(c, 'volume_step_rate') else 1
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .25 if not V[5] else .1
if len(sys.argv) > 6: R.threads_mode = 'FIXED'; R.threads = int(sys.argv[6])
bpy.ops.render.render(write_still=True)
