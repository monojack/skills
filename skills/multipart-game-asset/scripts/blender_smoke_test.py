"""Isolated synthetic DCC roundtrip; does not test AI generation or an actual game asset."""
import argparse
import sys
import bpy, math, json, os
from mathutils import Vector
from pathlib import Path
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output-dir", required=True, type=Path)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
if not bpy.app.background:
    raise RuntimeError("Run in a new background Blender process, not in an open project.")
out = args.output_dir.resolve()
out.mkdir(parents=True, exist_ok=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True); bpy.context.view_layer.objects.active=obj
def material(obj, name):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    obj.data.materials.append(mat); return mat
def cube(name, loc, scale):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return ob
# A matched high/low pair with bevel detail, UV then real selected-to-active normal bake.
low=cube('BakeLow',(4,0,0),(1,1,1))
high=low.copy(); high.data=low.data.copy(); sc.collection.objects.link(high); high.name='BakeHigh'
active(high)
bev=high.modifiers.new('Source bevel','BEVEL'); bev.width=.08; bev.segments=4
bpy.ops.object.modifier_apply(modifier=bev.name)
m=material(low,'Baked surface')
im=bpy.data.images.new('Fixture_Normal',width=128,height=128,alpha=False)
im.colorspace_settings.name='Non-Color'
n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im
m.node_tree.nodes.active=n
sc.render.engine='CYCLES'; sc.cycles.samples=1
active(low); high.select_set(True)
bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',use_selected_to_active=True,cage_extrusion=.1,max_ray_distance=.2,margin=2)
im.filepath_raw=str(out/'Fixture_Normal.png'); im.file_format='PNG'; im.save()
pix=list(im.pixels)
assert max(pix[i] for i in range(0,len(pix),4))-min(pix[i] for i in range(0,len(pix),4))>.1, 'normal map has no red variation'
assert len(high.data.polygons)>len(low.data.polygons)
bake={'high_faces':len(high.data.polygons),'low_faces':len(low.data.polygons),'uv_sets':len(low.data.uv_layers),'map_bytes':os.stat(im.filepath_raw).st_size}
im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'bake.blend'))
# Independent skinned sleeve and rigid accessory, sharing one skeleton.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0))
arm=bpy.context.object; arm.name='SharedRig'
b=arm.data.edit_bones[0]; b.name='Upper'; b.head=(0,0,0); b.tail=(0,0,1)
fore=arm.data.edit_bones.new('Fore'); fore.head=(0,0,1); fore.tail=(0,0,2); fore.parent=b; fore.use_connect=True
bpy.ops.object.mode_set(mode='OBJECT')
# Ring mesh, continuous across joint.
nr=12; zs=[0,.5,.75,.9,1,1.1,1.25,1.5,2]
verts=[(.2*math.cos(2*math.pi*i/nr),.2*math.sin(2*math.pi*i/nr),z) for z in zs for i in range(nr)]
faces=[(j*nr+i,j*nr+(i+1)%nr,(j+1)*nr+(i+1)%nr,(j+1)*nr+i) for j in range(len(zs)-1) for i in range(nr)]
me=bpy.data.meshes.new('SleeveGeometry'); me.from_pydata(verts,[],faces); me.update()
sleeve=bpy.data.objects.new('Sleeve',me); sc.collection.objects.link(sleeve)
uv=me.uv_layers.new(name='SurfaceUV')
for poly in me.polygons:
    row=poly.index//nr; col=poly.index%nr
    for loop,coord in zip(poly.loop_indices, [(col/nr,row/(len(zs)-1)),((col+1)/nr,row/(len(zs)-1)),((col+1)/nr,(row+1)/(len(zs)-1)),(col/nr,(row+1)/(len(zs)-1))]): uv.data[loop].uv=coord
material(sleeve,'Cloth')
plate=cube('RigidPlate',(.34,0,.55),(.12,.22,.35)); material(plate,'Plate')
def bind(ob):
    ob.parent=arm
    mod=ob.modifiers.new('Shared rig','ARMATURE'); mod.object=arm
    return ob.vertex_groups.new(name='Upper'),ob.vertex_groups.new(name='Fore')
g1,g2=bind(sleeve)
for v in sleeve.data.vertices:
    w=max(0,min(1,(v.co.z-.75)/.5))
    if w<1:g1.add([v.index],1-w,'REPLACE')
    if w>0:g2.add([v.index],w,'REPLACE')
g1,g2=bind(plate); g1.add(list(range(len(plate.data.vertices))),1,'REPLACE')
fore=arm.pose.bones['Fore']; fore.rotation_mode='XYZ'
for f,a in [(1,0),(11,math.radians(65))]:
    fore.rotation_euler.x=a; fore.keyframe_insert('rotation_euler',frame=f)
sc.frame_start=1; sc.frame_end=11
def cent(ob):
    o=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); return sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
def motion(sleeve,plate,start=1,end=11):
    s=bpy.context.scene
    s.frame_set(start); p1=cent(plate); u1=cent(sleeve)
    s.frame_set(end); p2=cent(plate); u2=cent(sleeve)
    return (u2-u1).length,(p2-p1).length
orig=motion(sleeve,plate)
assert orig[0]>.2 and orig[1]<.0001, orig
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'assembly.blend'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=str(out/'assembly.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(out/'assembly.fbx'))
meshes={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
assert set(meshes)=={'Sleeve','RigidPlate'},list(meshes)
assert len(rigs)==1 and set(rigs[0].data.bones.keys())=={'Upper','Fore'}
for o in meshes.values():
    assert len(o.data.uv_layers)>0 and len(o.data.materials)>0
    assert any(m.type=='ARMATURE' and m.object==rigs[0] for m in o.modifiers)
    for v in o.data.vertices: assert abs(sum(g.weight for g in v.groups)-1)<.00001
assert len(meshes['Sleeve'].data.polygons)==(len(zs)-1)*nr
assert len(meshes['RigidPlate'].data.polygons)==6
span=list(rigs[0].animation_data.action.frame_range)
assert abs((span[1]-span[0])-10)<.001
rt=motion(meshes['Sleeve'],meshes['RigidPlate'],int(span[0]),int(span[1]))
assert abs(rt[0]-orig[0])<.001 and rt[1]<.0001, (orig,rt)
result={'blender':bpy.app.version_string,'bake':bake,'objects':{k:{'polygons':len(o.data.polygons),'quads':sum(len(f.vertices)==4 for f in o.data.polygons),'uv_sets':len(o.data.uv_layers)} for k,o in meshes.items()},'bone_names':list(rigs[0].data.bones.keys()),'imported_frame_range':span,'before_motion':orig,'after_motion':rt,'status':'pass'}
(out/'result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
