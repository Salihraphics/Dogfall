"""Game export: python3 export.py <0|1|2|kaan|f15|f22>  -> ../game/public/assets/f16_lodN.glb (0 = hero, 1 = mid, 2 = far)"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); KAAN = '' if sys.argv[1].isdigit() else sys.argv[1]; L = 1 if KAAN else int(sys.argv[1]); OUT = f"{HERE}/../game/public/assets/{KAAN if KAAN else f'f16_lod{L}'}.glb"
bpy.ops.wm.open_mainfile(filepath=f'{HERE}/tex/_{KAAN}.blend' if KAAN else f'{HERE}/f16.blend' if L == 0 else f'{HERE}/tex/_lod1.blend'); S = bpy.context.scene; S.frame_set(1)
def drop(o): bpy.data.objects.remove(o)
for o in list(bpy.data.objects):
    if o.name == 'Afterburner' or (L == 2 and o.type == 'MESH' and (o.users_collection[0].name == 'Cockpit' and not o.name.startswith(('Canopy_Glass', 'Canopy_Aft_Glass', 'Pilot_Suit', 'Pilot_Helmet', 'Ejection', 'Instrument', 'Glareshield')) or o.name.startswith(('AoA', 'Antennas', 'Radome', 'Turbine', 'Fan_', 'Flameholder', 'Bay_', 'Gun_', 'Nozzle_Collar_Bolts')) or 'Hydraulics' in o.name)): drop(o)
g = bpy.data.materials['Canopy_Glass']; g.node_tree.nodes.clear()
for n in ('Canopy_Glass', 'HUD_Glass'):   # alpha glass for the realtime renderer
    m = bpy.data.materials[n]; nt = m.node_tree; nt.nodes.clear(); p = nt.nodes.new('ShaderNodeBsdfPrincipled'); q = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(p.outputs[0], q.inputs[0]); p.inputs['Base Color'].default_value = (.05, .055, .06, 1); p.inputs['Roughness'].default_value = .05; p.inputs['Alpha'].default_value = .28 if n[0] == 'C' else .12; m.surface_render_method = 'BLENDED'
    if KAAN == 'f22' and n[0] == 'C': p.inputs['Base Color'].default_value = (.30, .17, .045, 1); p.inputs['Alpha'].default_value = .36   # gold-tinted canopy
px = 2048 if KAAN else {0: 2048, 1: 1024, 2: 512}[L]
for im in bpy.data.images:
    if im.size[0] > px: im.scale(px, px*im.size[1]//im.size[0])
if L:
    r = {1: .32, 2: .16}[L]
    for o in bpy.data.objects:
        if o.type == 'MESH' and len(o.data.polygons) > 60 and not o.get('keep'):
            if o.data.shape_keys:
                if L == 1: continue
                o.shape_key_clear()
            m = o.modifiers.new('lod', 'DECIMATE'); m.ratio = (.34 if L == 1 else .15) if o.name == 'Airframe' else r; o.modifiers.move(len(o.modifiers)-1, 0)
    dg = bpy.context.evaluated_depsgraph_get()
tri = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type == 'MESH': me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tri += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
keys = any(o.type == 'MESH' and o.data.shape_keys for o in bpy.data.objects)
for o in bpy.data.objects:   # shape-keyed meshes cannot take modifiers on export; everything else is applied
    if o.type == 'MESH' and not o.data.shape_keys and o.modifiers: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=88, export_animations=True, export_animation_mode='SCENE', export_morph=True, export_morph_normal=False, export_draco_mesh_compression_enable=False)
print(f'LOD{L}: {tri} triangles, {os.path.getsize(OUT)/1e6:.1f} MB')
