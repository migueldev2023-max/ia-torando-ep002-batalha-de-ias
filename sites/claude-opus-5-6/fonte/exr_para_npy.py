"""blender -b -P fonte/exr_para_npy.py : abre todos os EXR de _trabalho/exr e salva matrizes numpy."""
import bpy, os, glob
import numpy as np
E = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_trabalho", "exr")
for f in glob.glob(os.path.join(E, "*.exr")):
    im = bpy.data.images.load(f)
    w, h = im.size
    p = np.empty(w * h * im.channels, np.float32)
    im.pixels.foreach_get(p)
    np.save(f[:-4] + ".npy", p.reshape(h, w, -1)[::-1])
    bpy.data.images.remove(im)
