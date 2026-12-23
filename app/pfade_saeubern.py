"""Schreibt Kopien von .blend-Dateien ohne persoenliche Ordnerpfade. Die Originale bleiben unberuehrt.
Start: HOME=/private/tmp blender -b --factory-startup --python app/pfade_saeubern.py -- <zielordner> datei.blend ..."""
import bpy, sys, os
ziel, *dateien = sys.argv[sys.argv.index('--')+1:]
for f in dateien:
    z = os.path.join(ziel, os.path.basename(f))
    if os.path.exists(z):
        print('GIBT ES SCHON', z)
        continue
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f), load_ui=False)
    bpy.context.preferences.filepaths.save_version = 0
    for i in bpy.data.images:
        i.filepath_raw = '//'+os.path.basename(i.filepath_raw) if i.filepath_raw else ''
        for p in i.packed_files:
            p.filepath = '//'+os.path.basename(p.filepath)
    for s in bpy.data.scenes:
        s.render.filepath = '//bild'
    for t in bpy.data.texts:
        t.filepath = ''
    bpy.ops.wm.save_as_mainfile(filepath=z, compress=True, copy=True, relative_remap=False)
    print('SAUBER', os.path.basename(f), os.path.getsize(f) >> 20, os.path.getsize(z) >> 20)
