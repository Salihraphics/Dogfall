"""[JET=f15] python3 kaan/render.py <view> <out.png> [w h samples threads]"""
import bpy, sys, os
from mathutils import Vector
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); v, out = sys.argv[1:3]; W, Hh, SPP, TH = [int(x) for x in (sys.argv[3:7] or (1920, 1080, 96, 0))]
bpy.ops.wm.open_mainfile(filepath=f"{H}/tex/_{os.environ.get('JET', 'kaan')}.blend"); S = bpy.context.scene
V = {'front': ((0, 42, .2), (0, 0, .3), 95, 1, 1), 'fq': ((-15, 21, 3.2), (.4, 1.0, 0), 48, 1, 1), 'rq': ((14, -21, 5.5), (0, -1, 0), 48, 130, 0), 'side': ((-42, 1.4, .8), (0, 1.4, .3), 66, 130, 0), 'top': ((-.01, 1.4, 42), (0, 1.4, 0), 62, 130, 0), 'hi': ((-9, 20, 13), (0, 1.5, 0), 48, 130, 0), 'bottom': ((-11, 14, -14), (0, 1, 0), 44, 130, 0), 'pit': ((-3.6, 9.4, 2.7), (0, 6.6, 1.1), 50, 1, 1), 'gear': ((-7, 6.5, -1.2), (0, 1.2, -1.2), 34, 1, 1), 'tail': ((3.5, -12, 2.2), (0, -6, .2), 40, 1, 1)}[v]
GZ = {'f15': -2.4, 'f22': -2.0}.get(os.environ.get('JET'), -2.2); S.frame_set(V[3]); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); cam.location = V[0]; cam.rotation_euler = (Vector(V[1])-Vector(V[0])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = V[2]; cam.data.clip_end = 500; S.camera = cam
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .50, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = 3.2; l.data.angle = .02; l.rotation_euler = (.75, .35 if v != 'bottom' else 2.6, .5); S.collection.objects.link(l)
if V[4]:
    me = bpy.data.meshes.new('f'); k = 300; me.from_pydata([(-k, -k, GZ), (k, -k, GZ), (k, k, GZ), (-k, k, GZ)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('f'); m.diffuse_color = (.3, .3, .3, 1); me.materials.append(m); S.collection.objects.link(bpy.data.objects.new('f', me))
R = S.render; R.engine = 'CYCLES'; R.resolution_x, R.resolution_y = W, Hh; R.resolution_percentage = 100; R.filepath = out; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 5; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .1
if TH: R.threads_mode = 'FIXED'; R.threads = TH
bpy.ops.render.render(write_still=True)
