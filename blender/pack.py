"""python3 pack.py <out.blend>: self-contained copy with textures packed, afterburner and gear timeline ready to use"""
import bpy, sys, os
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'f16.blend')); bpy.context.scene.frame_set(1); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True, copy=True); print('packed', [(i.name, bool(i.packed_file)) for i in bpy.data.images if i.type == 'IMAGE'])
