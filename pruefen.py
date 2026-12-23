import bpy,sys,mathutils
print('DATEI',bpy.path.basename(bpy.data.filepath)); D=bpy.data
fehl=[i.name for i in D.images if i.source=='FILE' and not i.packed_file]; ohne=[o.name for o in D.objects if o.type=='MESH' and any(s.material is None for s in o.material_slots)]
print('  fehlende Bilder',fehl,'| Bibliotheken',len(D.libraries),'| ohne Material',ohne,'| Aktionen',len(D.actions),'| Bilder',bpy.context.scene.frame_end)
sc=bpy.context.scene; w=next(o for o in D.objects if o.name.startswith('WAFFE_')); R=D.objects['Arm_R']; e=[]
for f in range(1,sc.frame_end+1,6): sc.frame_set(f); e.append((w.matrix_world.inverted()@R.matrix_world@R.pose.bones['hand'].matrix).translation.copy())
print('  rechte Hand gegen Waffe: max Drift %.2f mm'%(max((x-e[0]).length for x in e)*1000))
