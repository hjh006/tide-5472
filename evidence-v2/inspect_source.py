import bpy, json, pathlib, sys
root=pathlib.Path(bpy.data.filepath).parent.parent
m=json.loads((root/'manifest.json').read_text())
assert bpy.app.version[:3]==(4,3,2)
assert not bpy.data.libraries
assert not [p for p in bpy.utils.blend_paths(absolute=False, packed=False) if p]
assert not [x for x in bpy.data.images if x.source=='FILE' and not x.packed_file]
assert not [x for x in bpy.data.objects if x.type=='FONT']
shots=[]
for sc in sorted(bpy.data.scenes,key=lambda x:x.frame_start):
 bpy.context.window.scene=sc
 cfg=sc.render;fmt=cfg.image_settings
 assert (cfg.resolution_x,cfg.resolution_y,cfg.resolution_percentage,cfg.fps/cfg.fps_base,fmt.file_format,fmt.color_mode,fmt.color_depth)==(1280,720,100,24,'PNG','RGB','16')
 assert sc.camera is not None and sc.camera.animation_data and sc.camera.animation_data.action
 assert cfg.engine=='CYCLES' and sc.cycles.device=='CPU'
 p=[]
 for f in [sc.frame_start,(sc.frame_start+sc.frame_end)//2,sc.frame_end]:
  sc.frame_set(f);cam=sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()); p.append(tuple(round(v,6) for row in cam.matrix_world for v in row))
 assert len(set(p))>=2
 assert cfg.filepath.startswith('//')
 shot=dict(name=sc.name,range=[sc.frame_start,sc.frame_end],meshes=sum(o.type=='MESH' for o in sc.objects),mat_slots=sum(len(o.material_slots) for o in sc.objects if o.type=='MESH'),poses=len(set(p)),samples=sc.cycles.samples,look=sc.view_settings.look,engine=cfg.engine,device=sc.cycles.device,render_path=cfg.filepath,rigid=bool(sc.rigidbody_world),animated=sum(bool(o.animation_data and o.animation_data.action) for o in sc.objects))
 shots.append(shot)
assert [s['range'] for s in shots]==([[1,336]] if str(m['order'])=='5484' else [[1,96],[97,216],[217,336]])
print('SCENE_JSON '+json.dumps(shots,ensure_ascii=False))