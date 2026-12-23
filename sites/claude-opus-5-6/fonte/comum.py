"""Peças reutilizadas pelas cenas de Véspera Oca (Blender 4.5, Cycles). Tudo modelado por código."""
import bpy, math, random, os
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
TMP = os.path.join(RAIZ, "_trabalho", "exr")
os.makedirs(TMP, exist_ok=True)
LAMPIAO = (1.0, 0.56, 0.20)
TAU = math.tau


# ---------- cena ----------
def nova(w, h, amostras=128):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    c = s.cycles
    c.device, c.samples, c.use_denoising = "GPU", amostras, True
    c.denoiser, c.denoising_input_passes = "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    c.max_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 8, 5, 8, 12
    c.sample_clamp_indirect, c.caustics_reflective, c.caustics_refractive = 6, False, False
    s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = "Raw"
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_depth = "16"
    return s


def camera(pos, alvo=None, lente=35, shift=(0, 0), horizontal=True):
    from mathutils import Vector
    cd = bpy.data.cameras.new("cam")
    cd.lens, cd.clip_end, cd.shift_x, cd.shift_y = lente, 6000, *shift
    o = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(o)
    o.location = pos
    d = Vector(alvo or (pos[0], pos[1] + 10, pos[2])) - Vector(pos)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def passe(nome, dados=False):
    """Renderiza o estado atual para EXR linear. dados=True grava também normal, albedo e profundidade."""
    s = bpy.context.scene
    vl = s.view_layers[0]
    s.use_nodes = dados
    if dados:
        vl.use_pass_z = True
        vl.cycles.denoising_store_passes = True
        t = s.node_tree
        t.nodes.clear()
        rl = t.nodes.new("CompositorNodeRLayers")
        fo = t.nodes.new("CompositorNodeOutputFile")
        fo.base_path = TMP
        fo.format.file_format, fo.format.color_depth = "OPEN_EXR", "32"
        fo.file_slots.clear()
        for slot, sai in (("prof", "Depth"), ("normal", "Denoising Normal"), ("albedo", "Denoising Albedo")):
            fo.file_slots.new(f"{nome}-{slot}-")
            t.links.new(rl.outputs[sai], fo.inputs[-1])
        co = t.nodes.new("CompositorNodeComposite")
        t.links.new(rl.outputs["Image"], co.inputs[0])
    s.render.filepath = os.path.join(TMP, nome + ".exr")
    bpy.ops.render.render(write_still=True)
    print("PASSE", nome, flush=True)


# ---------- materiais ----------
class Nos:
    """Atalho para montar árvores de nós: n('ShaderNodeMath', op='MULTIPLY', e=[a, 2])"""
    def __init__(self, tree):
        self.t = tree
        tree.nodes.clear()

    def __call__(self, tipo, e=(), **kw):
        n = self.t.nodes.new("ShaderNode" + tipo)
        for k, v in kw.items():
            setattr(n, {"op": "operation"}.get(k, k), v)
        for i, v in (e.items() if isinstance(e, dict) else enumerate(e)):
            if v is None:
                continue
            if isinstance(v, bpy.types.Node):
                v = v.outputs[0]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                if isinstance(v, tuple) and len(v) == 3 and n.inputs[i].type == "RGBA":
                    v = (*v, 1)
                n.inputs[i].default_value = v
        return n

    def conta(self, op, *e):
        return self("Math", e, op=op)

    def degrau(self, v, a, b, c=0.0, d=1.0):
        n = self("MapRange", {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type="SMOOTHSTEP")
        return n.outputs[0]

    def mistura(self, f, a, b):
        n = self("Mix", data_type="RGBA")
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.Node):
                v = v.outputs[0]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) else v
        return n.outputs[2]

    def ruido(self, vec, escala, det=6, rug=0.6):
        return self("TexNoise", {0: vec, 2: escala, 3: det, 4: rug}).outputs[0]

    def esticado(self, vec, esc):
        return self("Mapping", {0: vec, 3: esc}).outputs[0]


def material(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    return m, Nos(m.node_tree)


def principled(n, cor, rug, metal=0.0, bump=None, forca=0.3, dist=0.05, **extra):
    e = {"Base Color": cor, "Roughness": rug, "Metallic": metal, **extra}
    if bump is not None:
        e["Normal"] = n("Bump", {"Strength": forca, "Distance": dist, "Height": bump})
    return n("BsdfPrincipled", e)


def saida(n, sh):
    n("OutputMaterial", [sh])


def mat_bronze(nome="bronze", patina=0.5, quente=(0.30, 0.165, 0.075), verde=(0.085, 0.27, 0.235), escala=1.0):
    m, n = material(nome)
    co = n("TexCoord").outputs["Object"]
    riscos = n.ruido(n.esticado(co, (1.6 * escala, 1.6 * escala, 0.22 * escala)), 1.0, 9, 0.68)
    manchas = n.ruido(co, 0.55 * escala, 8, 0.65)
    fino = n.ruido(co, 9 * escala, 6, 0.7)
    aresta = n.degrau(n("NewGeometry").outputs["Pointiness"], 0.5, 0.56)
    soma = n.conta("ADD", n.conta("MULTIPLY", riscos, 0.6), n.conta("MULTIPLY", manchas, 0.4))
    f = n.degrau(soma, patina - 0.09, patina + 0.07)
    f = n.conta("MULTIPLY", f, n.conta("SUBTRACT", 1.0, n.conta("MULTIPLY", aresta, 0.85)))
    f = n.conta("MULTIPLY", f, n.degrau(fino, 0.25, 0.5, 0.55, 1.0))
    metal = n.mistura(fino, tuple(c * 0.55 for c in quente), quente)
    metal = n.mistura(aresta, metal, tuple(min(1, c * 2.1) for c in quente))
    sal = n.mistura(n.degrau(manchas, 0.5, 0.75), verde, (0.30, 0.42, 0.36))
    a = principled(n, metal, n.degrau(fino, 0.3, 0.7, 0.30, 0.55), 1.0, fino, 0.25, 0.03)
    b = principled(n, sal, 0.85, 0.0, fino, 0.5, 0.06)
    saida(n, n("MixShader", [f, a, b]))
    return m


def mat_simples(nome, cor, rug=0.8, metal=0.0, escala=6.0, forca=0.4, dist=0.03, var=0.5):
    m, n = material(nome)
    co = n("TexCoord").outputs["Object"]
    r = n.ruido(co, escala, 7, 0.65)
    saida(n, principled(n, n.mistura(n.degrau(r, 0.3, 0.7), tuple(c * var for c in cor), cor), rug, metal, r, forca, dist))
    return m


def mat_luz(nome, forca, cor=LAMPIAO):
    m, n = material(nome)
    saida(n, n("Emission", [cor, forca]))
    return m


def mat_vidro(nome="vidro", cor=(0.75, 0.93, 0.9), rug=0.04):
    m, n = material(nome)
    saida(n, n("BsdfPrincipled", {"Base Color": cor, "Roughness": rug, "Transmission Weight": 1.0, "IOR": 1.42}))
    return m


def mat_sal(agua=0.5, seco_em=None, raio=7.0, quanto=0.14):
    """Crosta de sal em polígonos com lâmina de água entre as arestas."""
    m, n = material("sal")
    co = n("TexCoord").outputs["Object"]
    torto = n("VectorMath", [co, n("VectorMath", [n("TexNoise", {0: co, 2: 0.7, 3: 3}).outputs[1], (0.9, 0.9, 0.0)], op="MULTIPLY")], op="ADD")
    vor = n("TexVoronoi", {0: torto, 2: 0.52}, feature="DISTANCE_TO_EDGE", voronoi_dimensions="2D").outputs[0]
    aresta = n.degrau(vor, 0.0, 0.11, 1.0, 0.0)
    grande = n.ruido(co, 0.045, 5, 0.55)
    if seco_em:  # clareira seca, onde a sombra possa cair
        dist = n("VectorMath", [co, seco_em], op="DISTANCE").outputs["Value"]
        grande = n.conta("ADD", grande, n.conta("MULTIPLY", n.degrau(dist, raio, 0.5), quanto))
    fino = n.ruido(co, 7, 7, 0.7)
    seco = n.degrau(grande, agua - 0.03, agua + 0.10)
    crosta = n.conta("MAXIMUM", n.conta("MULTIPLY", aresta, n.degrau(grande, agua - 0.14, agua + 0.02, 0.0, 1.0)), n.conta("MULTIPLY", seco, n.degrau(fino, 0.35, 0.55, 0.75, 1.0)))
    alt = n.conta("ADD", n.conta("MULTIPLY", aresta, 1.0), n.conta("MULTIPLY", fino, 0.35))
    sal = principled(n, n.mistura(fino, (0.30, 0.35, 0.34), (0.66, 0.68, 0.64)), 0.75, 0, alt, 0.7, 0.10)
    onda = n.ruido(n.esticado(co, (1.0, 2.4, 1.0)), 1.1, 3, 0.5)
    ag = principled(n, (0.006, 0.020, 0.020), 0.035, 0, onda, 0.05, 0.05, IOR=1.6)
    saida(n, n("MixShader", [n.degrau(crosta, 0.25, 0.7), ag, sal]))
    return m


# ---------- geometria ----------
def malha(nome, v, f, mat=None, suave=True, pai=None):
    me = bpy.data.meshes.new(nome)
    v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray):
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        k = f.shape[1]
        me.loops.add(f.size)
        me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
        me.polygons.add(len(f))
        me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
        me.update(calc_edges=True)
        me.validate()
    else:
        me.from_pydata([tuple(x) for x in v], [], f)
    if suave:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(nome, me)
    bpy.context.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    o.parent = pai
    return o


def grade(nu, nv, fecha_u=False):
    """Índices de quads de uma grade nu x nv (u varia primeiro)."""
    i, j = np.meshgrid(np.arange(nu if fecha_u else nu - 1), np.arange(nv - 1), indexing="ij")
    k = (i + 1) % nu
    return np.stack([i * nv + j, k * nv + j, k * nv + j + 1, i * nv + j + 1], -1).reshape(-1, 4)


def tubo(nome, pts, raio, mat=None, lados=10, pai=None, fecha=False, semente=None):
    """Tubo ao longo de pontos; raio escalar ou lista."""
    p = np.asarray(pts, float)
    n = len(p)
    r = np.broadcast_to(np.asarray(raio, float), (n,))
    t = np.gradient(p, axis=0) if not fecha else np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    ref = np.array([0, 0, 1.0]) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(t[0], ref)
    A = []
    for k in range(n):
        a = a - t[k] * a.dot(t[k])
        a /= np.linalg.norm(a) + 1e-9
        A.append(a.copy())
    A = np.array(A)
    B = np.cross(t, A)
    th = np.arange(lados) / lados * TAU
    v = p[None] + (np.cos(th)[:, None, None] * A[None] + np.sin(th)[:, None, None] * B[None]) * r[None, :, None]
    if semente is not None:
        v += np.random.default_rng(semente).normal(0, 0.10, v.shape) * r[None, :, None]
    f = grade(lados, n, True)
    if fecha:
        i = np.arange(lados); k = (i + 1) % lados
        f = np.vstack([f, np.stack([i * n + n - 1, k * n + n - 1, k * n, i * n], -1)])
    return malha(nome, v.reshape(-1, 3), f, mat, True, pai)


def torno(nome, perfil, mat=None, lados=96, pai=None, onda=None):
    """Sólido de revolução a partir de [(raio, z)]. onda(theta, z, r) devolve o novo raio."""
    p = np.asarray(perfil, float)
    th = np.arange(lados) / lados * TAU
    R = np.broadcast_to(p[:, 0], (lados, len(p)))
    T = np.broadcast_to(th[:, None], R.shape)
    if onda:
        R = onda(T, np.broadcast_to(p[:, 1], R.shape), R)
    v = np.stack([R * np.cos(T), R * np.sin(T), np.broadcast_to(p[:, 1], R.shape)], -1)
    return malha(nome, v.reshape(-1, 3), grade(lados, len(p), True), mat, True, pai)


def caixa(nome, c, d, mat=None, pai=None, rz=0.0):
    x, y, z = (k / 2 for k in d)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = malha(nome, v, f, mat, False, pai)
    o.location, o.rotation_euler = c, (0, 0, rz)
    return o


def suaviza(pts, n):
    """Catmull-Rom centrípeta simples por n pontos."""
    p = np.asarray(pts, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for s in np.linspace(0, len(p) - 1 - 1e-6, n):
        i = int(s); t = s - i
        a, b, c, d = q[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


# ---------- objetos do jogo ----------
FORA = [(1.0, 0.0), (0.985, 0.045), (0.93, 0.10), (0.83, 0.19), (0.735, 0.32), (0.67, 0.46), (0.63, 0.60), (0.605, 0.74), (0.59, 0.84), (0.56, 0.905), (0.48, 0.955), (0.33, 0.985), (0.16, 1.0), (0.0, 1.0)]
DENTRO = [(0.93, 0.0), (0.885, 0.045), (0.845, 0.10), (0.765, 0.19), (0.685, 0.32), (0.625, 0.46), (0.588, 0.60), (0.562, 0.74), (0.545, 0.82), (0.50, 0.87), (0.42, 0.91), (0.28, 0.935), (0.13, 0.945), (0.0, 0.945)]


def sino(R=6.2, H=12.0, mat=None, dentro=None, racha=True, frase="", colunas=720, linhas=420, pai=None, sol=True):
    """Sino com perfil real de fundição, frisos, inscrição em relevo e rachadura que atravessa a parede."""
    rng = np.random.default_rng(7)
    fo, de = suaviza(FORA, linhas), suaviza(DENTRO, linhas)
    zf = fo[:, 1]
    fris = sum(a * np.exp(-((zf - c) / w) ** 2) for c, w, a in ((0.085, .007, .016), (0.105, .007, .016), (0.165, .006, .012), (0.60, .006, .013), (0.618, .006, .013), (0.735, .006, .013), (0.753, .006, .013), (0.85, .008, .016)))
    rf = np.clip(fo[:, 0], 0, None) + fris * (zf < 0.95)
    laco_r = np.concatenate([rf, np.clip(de[::-1, 0], 0, None)]) * R
    laco_z = np.concatenate([zf, de[::-1, 1]]) * H
    zn = np.concatenate([zf, zf[::-1]])
    # rachadura: caminho quebrado e largura que morre em zc
    zc = 0.56
    nos = np.linspace(0, 1, 34)
    caminho = np.cumsum(rng.normal(0, 0.034, 34)); caminho -= caminho[0]
    tc = -math.pi / 2 - 0.40 + np.interp(zn, nos, caminho)
    larg = (0.058 * np.clip(1 - zn / zc, 0, 1) ** 0.65 * (1 + 0.45 * np.interp(zn, np.linspace(0, 1, 60), rng.normal(0, 1, 60)))).clip(0) if racha else zn * 0
    u = np.linspace(0, 1, colunas)[:, None]
    th = tc + larg + u * (TAU - 2 * larg)
    ondul = 1 + 0.004 * np.sin(3 * th + 1) + 0.003 * np.sin(7 * th + zn * 9)
    r = laco_r * ondul
    v = np.stack([r * np.cos(th), r * np.sin(th), np.broadcast_to(laco_z, th.shape)], -1).reshape(-1, 3)
    n = len(laco_r)
    f = grade(colunas, n)
    i = np.arange(colunas - 1)
    f = np.vstack([f, np.stack([i * n + n - 1, (i + 1) * n + n - 1, (i + 1) * n, i * n], -1)])  # boca
    k = np.arange(linhas - 1)
    for col, inv in ((0, False), (colunas - 1, True)):  # paredes da rachadura
        q = np.stack([k, k + 1, 2 * linhas - 2 - k, 2 * linhas - 1 - k], -1) + col * n
        f = np.vstack([f, q[:, ::-1] if inv else q])
    o = malha("sino", v, f, mat, True, pai)
    if dentro:  # interior com material próprio, menos pátina
        o.data.materials.append(dentro)
        nf = (colunas - 1) * (n - 1)
        idx = np.zeros(len(o.data.polygons), np.int32)
        idx[:nf] = (np.arange(nf) % (n - 1)) >= linhas
        o.data.polygons.foreach_set("material_index", idx)

    def raio(z):
        return np.interp(z / H, zf, rf) * R

    def aplica(ob, t0, z0):  # enrola uma malha plana (x, altura, relevo) na superfície do sino
        me = ob.data
        c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
        z = z0 + c[:, 1]; rr = raio(z); a = t0 + c[:, 0] / rr; rr = rr + c[:, 2]
        me.vertices.foreach_set("co", np.stack([rr * np.cos(a), rr * np.sin(a), z], -1).astype(np.float32).ravel())
        me.update()

    if frase:
        cu = bpy.data.curves.new("frase", "FONT")
        cu.font = bpy.data.fonts.load(os.path.join(RAIZ, "_trabalho", "GrenzeGotisch.ttf"))
        cu.body, cu.size, cu.extrude, cu.bevel_depth, cu.resolution_u = frase, 0.092 * H, 0.006 * H, 0.0018 * H, 3
        cu.align_x, cu.space_character = "CENTER", 1.05
        t = bpy.data.objects.new("frase", cu)
        bpy.context.collection.objects.link(t)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(t)
        fo_ = bpy.data.objects.new("frase", me)
        bpy.context.collection.objects.link(fo_)
        me.materials.clear(); me.materials.append(mat)
        aplica(fo_, -math.pi / 2, 0.648 * H)
        fo_.parent = pai
    if sol:  # sol de pálpebra fechada, em relevo
        s, e = 0.082 * H, 0.0065 * H
        partes = []
        circ = [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 65)[:-1]]
        partes.append(([(x * s, y * s, e) for x, y in circ], 0.010 * H, True))
        partes.append(([(x * s * .82, y * s * .82, e) for x, y in circ], 0.004 * H, True))
        palp = np.linspace(-0.62, 0.62, 24)
        partes.append(([(x * s, (-0.16 + 0.42 * (x / 0.62) ** 2 - 0.1) * s, e) for x in palp], 0.0065 * H, False))
        for x in np.linspace(-0.45, 0.45, 5):
            y = (-0.26 + 0.42 * (x / 0.62) ** 2)
            partes.append(([(x * s, y * s, e), (x * 1.25 * s, (y - 0.24) * s, e)], [0.005 * H, 0.0025 * H], False))
        for j in range(16):
            a = j / 16 * TAU + TAU / 32
            l = 1.95 if j % 2 else 1.6
            w = np.linspace(1.16, l, 14)
            on = 0.09 * np.sin((w - 1.16) / (l - 1.16) * TAU) * (j % 2)
            pts = [((k * math.cos(a) - q * math.sin(a)) * s, (k * math.sin(a) + q * math.cos(a)) * s, e * 0.6) for k, q in zip(w, on)]
            partes.append((pts, np.linspace(0.0095, 0.001, 14) * H, False))
        for pts, ra, fe in partes:
            aplica(tubo("sol", pts, ra, mat, 8, pai, fe), -math.pi / 2 + 0.16, 0.42 * H)
    # asas da coroa e argola
    for j in range(6):
        a = j / 6 * TAU + 0.3
        arco = suaviza([(0.30, .975), (0.315, 1.05), (0.26, 1.125), (0.13, 1.14), (0.06, 1.10), (0.05, .98)], 40)
        tubo("asa", [(q * R * math.cos(a), q * R * math.sin(a), z * H) for q, z in arco], 0.038 * R, mat, 12, pai)
    torno("miolo", [(0, .97 * H), (.10 * R, .97 * H), (.085 * R, 1.08 * H), (.10 * R, 1.15 * H), (.06 * R, 1.19 * H), (0, 1.19 * H)], mat, 24, pai)
    return o


def corrente(z0, n, L=3.0, W=1.55, esp=0.27, mat=None, pai=None):
    for k in range(n):
        s = (L - W) / 2
        t = np.linspace(0, TAU, 48, endpoint=False)
        x = np.cos(t) * (W / 2 - esp / 2)
        z = np.sin(t) * (W / 2 - esp / 2) + np.where(np.sin(t) >= 0, s, -s)
        q = z0 + k * (L - 2 * esp * 1.02) + L / 2
        zero = np.zeros_like(x)
        a = 0.35 + (math.pi / 2 if k % 2 else 0) + 0.06 * math.sin(k * 2.1)
        tubo("elo", np.stack([x * math.cos(a), x * math.sin(a), z + q], -1), esp / 2, mat, 14, pai, True)


def lanterna(pos, esc=1.0, ferro=None, luz=None, pai=None, forca=0):
    """Gaiola de ferro, vidro/chama e luz pontual opcional."""
    g = bpy.data.objects.new("lanterna", None)
    bpy.context.collection.objects.link(g)
    g.location, g.scale, g.parent = pos, (esc,) * 3, pai
    torno("chama", [(0, -.085), (.045, -.08), (.055, 0), (.045, .08), (0, .085)], luz, 16, g)
    torno("base", [(0, -.13), (.085, -.13), (.085, -.10), (.06, -.09), (0, -.09)], ferro, 8, g)
    torno("tampa", [(.10, .09), (.105, .10), (.05, .17), (.025, .19), (.03, .21), (0, .22)], ferro, 8, g)
    for j in range(6):
        a = j / 6 * TAU
        tubo("vareta", [(.075 * math.cos(a), .075 * math.sin(a), z) for z in (-.11, 0, .1)], .006, ferro, 6, g)
    tubo("alca", [(.045 * math.cos(a), 0, .245 + .045 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .006, ferro, 6, g, True)
    if forca:
        l = bpy.data.lights.new("lamp", "POINT")
        l.energy, l.color, l.shadow_soft_size = forca, LAMPIAO, 0.09 * esc
        lo = bpy.data.objects.new("lamp", l)
        bpy.context.collection.objects.link(lo)
        lo.parent = g
        for c in g.children:  # as varetas não podem apagar a própria luz
            if c.type == "MESH":
                c.visible_shadow = False
    return g


def ilca(pos, esc=1.0, rz=0.0, mats=None, luz=None, forca=0):
    """Sineira encapuzada de costas: manto, capuz, malho no ombro e lanterna erguida."""
    pano, ferro, madeira = mats
    g = bpy.data.objects.new("ilca", None)
    bpy.context.collection.objects.link(g)
    g.location, g.scale, g.rotation_euler = pos, (esc,) * 3, (0, 0, rz)

    def pano_corpo(nome, z0, z1, raios, prof, dobra, vento, nf, fase):
        nt, nz = 220, 90
        t = np.linspace(0, 1, nz)
        th = np.arange(nt) / nt * TAU
        T, Z = np.meshgrid(th, t, indexing="ij")
        r = np.interp(t, np.linspace(0, 1, len(raios)), raios)
        a = dobra * (1 - t) ** 0.8
        on = a * (np.sin(nf * T + fase + 1.3 * np.sin(2 * T) + 0.9 * Z) + 0.45 * np.sin(2.3 * nf * T + 2 * Z + fase))
        rr = r * (1 + on)
        x = rr * np.cos(T) + vento[0] * (1 - Z) ** 2.0 * (1 + 0.25 * np.sin(3 * T))
        y = rr * prof * np.sin(T) + vento[1] * (1 - Z) ** 2.0
        z = z0 + (z1 - z0) * Z + 0.035 * (1 - Z) ** 3 * np.sin(5 * T + fase)
        return malha(nome, np.stack([x, y, z], -1).reshape(-1, 3), grade(nt, nz, True), pano, True, g)

    pano_corpo("manto", 0.06, 1.47, [.43, .375, .33, .295, .27, .25, .24, .225, .15, .075], .78, .17, (-.20, .05), 8, 0.4)
    pano_corpo("mantelete", 1.02, 1.50, [.335, .32, .30, .275, .22, .12], .84, .12, (-.045, 0), 9, 2.1)
    # capuz: elipsoide com bico caído para trás
    nt, nz = 64, 48
    T, F = np.meshgrid(np.arange(nt) / nt * TAU, np.linspace(0.02, math.pi - 0.35, nz), indexing="ij")
    x, y, z = np.sin(F) * np.cos(T) * .125, np.sin(F) * np.sin(T) * .15, np.cos(F) * .175
    b = np.clip(z / .175, 0, 1) ** 2
    y = y - b * 0.05
    x *= 1 + 0.03 * np.sin(6 * T + 9 * z)
    malha("capuz", np.stack([x, y, z + 1.58], -1).reshape(-1, 3), grade(nt, nz, True), pano, True, g)
    # braço direito com a lanterna
    m = (0.60, 0.10, 1.40)
    tubo("manga", suaviza([(.17, 0, 1.38), (.33, .02, 1.33), (.47, .07, 1.36), (.57, .10, 1.40)], 18), np.interp(np.linspace(0, 1, 18), [0, .6, 1], [.085, .07, .078]), pano, 14, g)
    tubo("mao", [(.55, .09, 1.395), (.60, .10, 1.40), (.635, .105, 1.395)], [.03, .038, .02], madeira, 8, g)
    tubo("fio", [(m[0], m[1], 1.40), (m[0], m[1], 1.29)], .006, ferro, 6, g)
    lanterna((m[0], m[1], 1.03), 1.05, ferro, luz, g, forca)
    # malho no ombro esquerdo
    a, b_ = np.array((-.10, -.22, .92)), np.array((-.40, -.10, 2.02))
    tubo("cabo", [a + (b_ - a) * k for k in np.linspace(0, 1, 8)], .020, madeira, 10, g, semente=2)
    d = (b_ - a) / np.linalg.norm(b_ - a)
    lado = np.cross(d, (0, 1, 0)); lado /= np.linalg.norm(lado)
    c = b_ - d * 0.04
    pf = [(-.21, .085), (-.20, .105), (-.13, .105), (-.12, .085), (.12, .085), (.13, .105), (.20, .105), (.21, .085)]
    pts = [c + lado * -.212] + [c + lado * k for k, _ in pf] + [c + lado * .212]
    tubo("cabeca", pts, [.001] + [q for _, q in pf] + [.001], ferro, 20, g)
    tubo("braco2", suaviza([(-.17, 0, 1.37), (-.25, -.13, 1.20), (-.17, -.24, 1.12)], 12), .068, pano, 12, g)
    for s in (-1, 1):
        torno("bota", [(0, 0), (.07, 0), (.075, .06), (.055, .14), (0, .2)], madeira, 12, g).location = (s * .1 - .03, .02 * s, 0)
    return g


def poste(pos, h=2.6, inclina=0.0, lado=1, ferro=None, madeira=None, luz=None, forca=0, semente=1):
    rng = np.random.default_rng(semente)
    g = bpy.data.objects.new("poste", None)
    bpy.context.collection.objects.link(g)
    g.location = pos
    z = np.linspace(-0.4, h, 14)
    x = inclina * np.clip(z / h, 0, None) ** 1.3 + rng.normal(0, 0.012, 14)
    tubo("tronco", np.stack([x, rng.normal(0, 0.012, 14), z], -1), np.linspace(.085, .05, 14), madeira, 10, g, semente=semente)
    X = x[-2]
    br = suaviza([(X, 0, h * .93), (X + lado * .22, 0, h * .99), (X + lado * .5, 0, h * .97), (X + lado * .56, 0, h * .93)], 16)
    tubo("braco", br, .018, ferro, 8, g)
    lanterna((br[-1][0], 0, h * .93 - .30), 1.15, ferro, luz, g, forca)
    return g


def agulha(pos, altura=60.0, raio=22.0, casas=420, mats=None, semente=3, esc=1.0, acesas=.42):
    """Rochedo com casas empilhadas em espiral e janelas emissivas num objeto separado."""
    rocha, parede, telha, luz = mats
    rng = np.random.default_rng(semente)
    g = bpy.data.objects.new("candeal", None)
    bpy.context.collection.objects.link(g)
    g.location, g.scale = pos, (esc,) * 3

    def r_em(t):
        return raio * (1 - 0.84 * t ** 0.62) * (1 + .10 * math.sin(t * 17 + semente))

    def onda(T, Z, R):
        return R * (1 + .10 * np.sin(3 * T + Z * .13) + .07 * np.sin(7 * T - Z * .3) + .05 * np.sin(17 * T + Z * 1.1))
    zt = np.linspace(-2, altura, 90)
    torno("rocha", [(max(r_em(max(z, 0) / altura) * .86, .1), z) for z in zt] + [(0, altura)], rocha, 120, g, onda)
    V, F, VT, FT, VJ, FJ = [], [], [], [], [], []

    def quad(Vs, Fs, pts):
        b = len(Vs); Vs.extend(pts); Fs.append(tuple(range(b, b + len(pts))))
    for i in range(casas):
        t = (i / casas) ** 0.9 * 0.97
        a = i * 2.399963 + rng.normal(0, .15)
        z = t * altura + rng.normal(0, .5)
        R = r_em(t) * (0.84 + rng.uniform(0, .20))
        k = 1.25 - .45 * t
        w, d, h = rng.uniform(2.2, 4.2) * k, rng.uniform(2.6, 4.4) * k, rng.uniform(3.0, 7.5) * k
        ca, sa = math.cos(a), math.sin(a)
        tor = rng.normal(0, .05)

        def P(x, y, zz):  # x tangencial, y radial
            x2 = x + tor * (zz) * .6
            return (R * ca + y * ca - x2 * sa, R * sa + y * sa + x2 * ca, z + zz)
        ov = 1.10  # andar de cima em balanço
        b = h * .5
        q = lambda s, zz: [P(-w / 2 * s, -d / 2 * s, zz), P(w / 2 * s, -d / 2 * s, zz), P(w / 2 * s, d / 2 * s, zz), P(-w / 2 * s, d / 2 * s, zz)]
        for s0, z0, s1, z1 in ((1, -3, 1, b), (ov, b, ov * 1.02, h)):
            A, B = q(s0, z0), q(s1, z1)
            for j in range(4):
                quad(V, F, [A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]])
        quad(V, F, q(ov, b)[::-1])
        s = ov * 1.02
        top = h + rng.uniform(.8, 1.3) * w * .62
        e = 1.16
        A = [P(-w / 2 * s * e, -d / 2 * s * e, h - .15), P(w / 2 * s * e, -d / 2 * s * e, h - .15), P(w / 2 * s * e, d / 2 * s * e, h - .15), P(-w / 2 * s * e, d / 2 * s * e, h - .15)]
        c0, c1 = P(0, -d / 2 * s * e, top), P(0, d / 2 * s * e, top)
        quad(VT, FT, [A[1], A[2], c1, c0]); quad(VT, FT, [A[3], A[0], c0, c1])
        quad(V, F, [P(w / 2 * s, d / 2 * s, h), P(-w / 2 * s, d / 2 * s, h), P(0, d / 2 * s, top - .1)])
        if rng.random() < .3:  # chaminé
            x0 = w * .25
            quad(V, F, [P(x0 - .25, d * .2, h), P(x0 + .25, d * .2, h), P(x0 + .25, d * .2, top + .8), P(x0 - .25, d * .2, top + .8)])
        for zz, sc in ((b * .35, 1.0), (b + (h - b) * .3, ov * 1.01)):
            nj = 1 if w < 3 else 2
            for j in range(nj):
                if rng.random() > acesas:
                    continue
                cx = (j - (nj - 1) / 2) * w * .42
                jw, jh = .26 * k, .48 * k
                y = d / 2 * sc + .03
                quad(VJ, FJ, [P(cx - jw, y, zz), P(cx + jw, y, zz), P(cx + jw, y, zz + 2 * jh), P(cx - jw, y, zz + 2 * jh)])
                if rng.random() < .3:
                    for sg in (-1, 1):
                        y0 = sg * (w / 2 * sc + .03)
                        quad(VJ, FJ, [P(y0, d * .1 - jw, zz), P(y0, d * .1 + jw, zz), P(y0, d * .1 + jw, zz + 2 * jh), P(y0, d * .1 - jw, zz + 2 * jh)])
    malha("casas", V, F, parede, False, g)
    tl = malha("telhados", VT, FT, telha, False, g)
    m = tl.modifiers.new("e", "SOLIDIFY"); m.thickness = .22
    j = malha("janelas", VJ, FJ, luz, False, g)
    return g, j


def cidade(pos, mats=None, esc=1.0, dens=1.0):
    """Candeal, a cidade vertical: agulhas de rocha, pontes e um farol no alto."""
    rocha, parede, telha, luz = mats
    x, y, z = pos
    A = [(0, 0, 70, 17, 300, 3), (-21 * esc, 6 * esc, 40, 13, 150, 8), (19 * esc, -4 * esc, 27, 14, 130, 12), (-37 * esc, -2 * esc, 17, 11, 70, 21)]
    for dx, dy, h, r, c, s in A:
        agulha((x + dx, y + dy, z), h, r, int(c * dens), mats, s, esc)
    top = z + 68 * esc
    for nome, m, pf in (("farol", parede, [(2.3, -6), (1.7, 9), (2.5, 9.6), (2.5, 10.4), (1.5, 10.5)]), ("facho", luz, [(0, 10.6), (1.2, 10.6), (1.2, 13), (0, 13)]), ("cupula", telha, [(1.9, 13), (1.2, 14.6), (.2, 16.5), (0, 19)])):
        torno(nome, [(a * esc, b * esc) for a, b in pf], m, 24).location = (x, y, top)
    for (x0, z0), (x1, z1) in (((-3, 31), (-19, 29)), ((4, 20), (17, 19)), ((-24, 14), (-35, 12))):
        k = np.linspace(0, 1, 16)
        tubo("ponte", np.stack([x + (x0 + (x1 - x0) * k) * esc, y + 0 * k - 3 * esc, z + (z0 + (z1 - z0) * k - 2.2 * np.sin(k * math.pi)) * esc], -1), .5 * esc, parede, 6)


def mundo(monta):
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    bpy.context.scene.world = w
    n = Nos(w.node_tree)
    d = n("TexCoord").outputs["Generated"]
    cor, forca = monta(n, d)
    n("OutputWorld", [n("Background", [cor, forca])])
    return w


def nuvens(n, d, esc=1.6, alonga=3.0):
    """Ruído projetado num teto plano, para as nuvens fugirem para o horizonte."""
    s = n("SeparateXYZ", [d])
    k = n.conta("ADD", n.conta("MAXIMUM", s.outputs[2], 0.0), 0.10)
    v = n("CombineXYZ", [n.conta("DIVIDE", s.outputs[0], k), n.conta("DIVIDE", n.conta("MULTIPLY", s.outputs[1], 1 / alonga), k), 0.0])
    return n.ruido(v, esc * .35, 8, .58), s.outputs[2]


def luz_area(pos, alvo, tam, energia, cor):
    from mathutils import Vector
    l = bpy.data.lights.new("area", "AREA")
    l.shape, l.size, l.energy, l.color = "DISK", tam, energia, cor
    o = bpy.data.objects.new("area", l)
    bpy.context.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o
