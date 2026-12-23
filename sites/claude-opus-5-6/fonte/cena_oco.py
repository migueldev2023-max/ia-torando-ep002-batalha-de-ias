"""O Oco: um véu encharcado que guarda a forma de quem já não está dentro. Tecido simulado sobre um busto, que some no render.
blender -b -P fonte/cena_oco.py -- [previa]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
previa = "previa" in sys.argv
s = nova(700 if previa else 1400, 800 if previa else 1600, 60 if previa else 320)

# busto: esfera com relevo de rosto, pescoço e ombros
def g(v, c, s):
    return np.exp(-((v - c) / s) ** 2)


T, P = np.meshgrid(np.arange(96) / 96 * TAU, np.linspace(.004, math.pi - .004, 84), indexing="ij")
x, y, z = np.sin(P) * np.cos(T) * .74, np.sin(P) * np.sin(T) * .90, np.cos(P) * 1.04
x *= 1 - .30 * np.clip(-(z + .10) / .9, 0, 1) ** 1.2
y = np.where(y < 0, y * (1 + .10 * np.clip(-z, 0, 1)), y * (1 - .18 * np.clip(-z, 0, 1)))
frente, ax = np.clip(-y / .55, 0, 1), np.abs(x)
nariz = np.clip((.16 - z) / .50, 0, 1) * (1 / (1 + np.exp(-(z + .36) / .025)))
D = (.36 * nariz ** .8 * g(x, 0, .085 + .06 * nariz) + .12 * g(z, .23, .085) * g(ax, .24, .26) - .34 * g(ax, .29, .155) * g(z, .055, .115)
     + .11 * g(ax, .44, .15) * g(z, -.18, .12) - .13 * g(ax, .40, .13) * g(z, -.50, .19) - .42 * g(x, 0, .155) * g(z, -.625, .155)
     + .06 * g(x, 0, .22) * g(z, -.42, .05) + .15 * g(x, 0, .20) * g(z, -.90, .11) - .05 * g(ax, .60, .12) * g(z, .12, .2))
y = y - D * frente
corpos = [malha("cabeca", np.stack([x, y, z], -1).reshape(-1, 3), grade(96, 84, True), None)]
corpos[0].rotation_euler = (math.radians(-11), math.radians(8), math.radians(-16))
o = torno("tronco", [(.02, -.45), (.36, -.5), (.38, -1.0), (.46, -1.22), (.85, -1.42), (1.45, -1.62), (1.78, -1.95), (1.84, -2.5), (1.7, -3.6)], None, 90)
o.scale, o.location = (1, .56, 1), (0, .20, 0)
corpos.append(o)
import bmesh
for o in corpos:  # a colisão só age no lado de fora: normais precisam apontar para fora
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.modifiers.new("c", "COLLISION")
    o.collision.use_culling = False
    o.collision.thickness_outer, o.collision.cloth_friction = .014, 40

N = 180
X, Y = np.meshgrid(np.linspace(-3.3, 3.3, N), np.linspace(-3.6, 3.0, N), indexing="ij")
r = np.random.default_rng(3)
Z = 1.36 + .05 * np.sin(X * 3.1 + 1) * np.sin(Y * 2.3) + r.normal(0, .002, X.shape)
veu = malha("veu", np.stack([X, Y, Z], -1).reshape(-1, 3), grade(N, N), None)
veu.rotation_euler = (0, 0, .5)
cl = veu.modifiers.new("t", "CLOTH")
st = cl.settings
st.quality, st.mass, st.air_damping = 6, .22, 1.2
st.tension_stiffness = st.compression_stiffness = 22; st.shear_stiffness = 7; st.bending_stiffness = .06
cl.collision_settings.collision_quality, cl.collision_settings.distance_min = 2, .012
F = 72
s.frame_end = F; cl.point_cache.frame_end = F
cache = os.path.join(TMP, f"veu-{N}-b.npy")
if os.path.exists(cache):
    co_ = np.load(cache)
else:
    for f in range(1, F + 1):
        s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = veu.evaluated_get(dg); mw = np.array(veu.matrix_world)
    co_ = np.empty(N * N * 3, np.float32); ev.data.vertices.foreach_get("co", co_); co_ = co_.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    np.save(cache, co_)
bpy.data.objects.remove(veu)

# sucção: o pano afunda no relevo do rosto como se alguém ainda puxasse o ar; as pregas mantêm a ordem
from mathutils import Vector
from mathutils.bvhtree import BVHTree
cab = corpos[0]; bpy.context.view_layer.update()
R = np.array(cab.matrix_world)[:3, :3]
L = co_ @ R
bvh = BVHTree.FromPolygons([tuple(v.co) for v in cab.data.vertices], [tuple(p.vertices) for p in cab.data.polygons])
G = 150
gx, gz = np.linspace(-1.1, 1.1, G), np.linspace(-1.35, 1.1, G)
rosto = np.full((G, G), np.nan)
for a in range(G):
    for b in range(G):
        h = bvh.ray_cast(Vector((gx[a], -3, gz[b])), Vector((0, 1, 0)))[0]
        if h is not None and h.y < .1: rosto[a, b] = h.y
ia = np.clip(((L[:, 0] + 1.1) / 2.2 * (G - 1)).round().astype(int), 0, G - 1)
ib = np.clip(((L[:, 2] + 1.35) / 2.45 * (G - 1)).round().astype(int), 0, G - 1)
frente = (L[:, 1] < .15) & (np.abs(L[:, 0]) < 1.1) & (L[:, 2] > -1.35) & (L[:, 2] < 1.1)
pano = np.full((G, G), 9.0); np.minimum.at(pano, (ia[frente], ib[frente]), L[frente, 1])
pano[pano > 5] = np.nan


def borra(m, vezes):  # média ignorando buracos
    v, k = np.nan_to_num(m), (~np.isnan(m)).astype(float)
    for _ in range(vezes):
        for q in (0, 1):
            v = (np.roll(v, 1, q) + 2 * v + np.roll(v, -1, q)) / 4; k = (np.roll(k, 1, q) + 2 * k + np.roll(k, -1, q)) / 4
    return v / np.maximum(k, 1e-6)


fundo_ = borra(rosto, 40)
vao = np.clip(borra(rosto, 3) + .35 * (borra(rosto, 3) - fundo_) - borra(pano, 10) - .03, 0, 1.3)
X_, Z_ = np.meshgrid(gx, gz, indexing="ij")
peso = np.exp(-(((X_ / .66) ** 2 + ((Z_ + .26) / .92) ** 2) ** 2.4))
desl = borra(vao * peso, 3)
sup = borra(pano, 10)
rel = np.where(frente, (L[:, 1] - sup[ia, ib]), 0)
L[:, 1] += np.where(frente, desl[ia, ib] - rel * .45 * peso[ia, ib] * (np.abs(rel) < .5), 0)
co_ = L @ R.T
F_ = grade(N, N)
P_ = co_.reshape(N, N, 3).astype(float)
Wp = (peso[ia, ib] * frente).reshape(N, N, 1)
for _ in range(6):  # alisa só onde houve sucção
    m_ = P_.copy(); m_[1:-1, 1:-1] = (P_[2:, 1:-1] + P_[:-2, 1:-1] + P_[1:-1, 2:] + P_[1:-1, :-2]) / 4
    P_ += (m_ - P_) * np.clip(Wp * 1.2, 0, .8)
veu = malha("veu", P_.reshape(-1, 3), F_, None)
sb = veu.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 2
for o in corpos: o.hide_render = "busto" not in sys.argv
veu.hide_render = "busto" in sys.argv

m, n = material("linho")
co = n("TexCoord").outputs["Object"]
trama = n.ruido(co, 60, 4, .7); sujo = n.ruido(co, 1.7, 7, .65)
baixo = n.degrau(n("SeparateXYZ", [n("NewGeometry").outputs["Position"]]).outputs[2], -.7, -2.0)
cor = n.mistura(n.degrau(sujo, .35, .65), (.16, .175, .165), (.42, .43, .39))
cor = n.mistura(n.conta("MULTIPLY", baixo, .85), cor, (.03, .045, .045))
b = n("Bump", {"Strength": .25, "Distance": .006, "Height": trama})
dif = principled(n, cor, .8, 0, trama, .25, .006)
tr = n("BsdfTranslucent", {"Color": n.mistura(n.degrau(sujo, .3, .7), (.50, .47, .40), (.84, .78, .66)), "Normal": b})
saida(n, n("MixShader", [n.conta("SUBTRACT", .34, n.conta("MULTIPLY", baixo, .26)), dif, tr]))
veu.data.materials.append(m)

camera((.35, -7.6, -.10), (.0, 0, -.42), 78)
luz_area((-3.4, -1.5, 3.0), (.1, -.3, -.3), .7, 230, (.62, .90, .90))
luz_area((-3.0, 3.0, 2.0), (0, 0, -.2), 1.4, 300, (.52, .88, .92))
luz_area((3.6, .9, .2), (0, 0, -.6), 1.2, 210, (.40, .76, .82))
mundo(lambda n, d: ((.004, .010, .011, 1), 1.0))
passe("oco-mudo")
if "busto" in sys.argv: sys.exit()
# ouvido: a voz acende por dentro
l = []
for p, e, t in (((0, .05, .12), 34, .16), ((0, .0, -.9), 26, .2), ((0, .1, -1.9), 40, .3)):
    d = bpy.data.lights.new("voz", "POINT"); d.energy, d.color, d.shadow_soft_size = e, LAMPIAO, t
    o = bpy.data.objects.new("voz", d); bpy.context.collection.objects.link(o); o.location = p; o.visible_camera = False
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.name.startswith("area"): o.data.energy *= .35
passe("oco-ouvido")
