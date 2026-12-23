"""Cenas da seção Universo. blender -b -P fonte/cenas_universo.py -- <alagados|candeal|bosque|vila|sinos|lanterna> [previa]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

arg = sys.argv[sys.argv.index("--") + 1:]
qual, previa = arg[0], "previa" in arg
W, H = {"vila": (2240, 960), "sinos": (900, 1080), "lanterna": (320, 480)}.get(qual, (1120, 1400))
if previa:
    W, H = W // 2, H // 2
s = nova(W, H, 40 if previa else 200)

ferro = mat_simples("ferro", (0.075, 0.07, 0.065), .45, .9, 14, .4, .01)
madeira = mat_simples("madeira", (0.13, 0.105, 0.085), .9, 0, 9, .7, .03)
casca = mat_simples("casca", (0.085, 0.080, 0.078), .95, 0, 7, 1.0, .05)
sudario = mat_simples("sudario", (0.34, 0.36, 0.34), .95, 0, 12, .3, .01)
rocha = mat_simples("rocha", (0.07, 0.09, 0.09), .95, 0, .6, .8, .5)
parede = mat_simples("parede", (0.20, 0.19, 0.17), .95, 0, .8, .4, .08)
telha = mat_simples("telha", (0.060, 0.065, 0.070), .9, 0, 2.0, .6, .1)
salm = mat_simples("salm", (0.66, 0.68, 0.64), .85, 0, 3.0, .5, .05, .7)
chama, janela = mat_luz("chama", 0), mat_luz("janela", 0)
ocos, rng = [], np.random.default_rng(5)


def forca(m, v):
    m.node_tree.nodes["Emission"].inputs[1].default_value = v


def oco(pos, esc=1.0, rz=0.0, semente=0):
    """Corpo coberto por um sudário: não há ninguém ali dentro."""
    r = np.random.default_rng(semente)
    nt, nz = 160, 130
    t = np.linspace(0, 1, nz)
    T, Z = np.meshgrid(np.arange(nt) / nt * TAU, t, indexing="ij")
    raio = np.interp(t, [0, .06, .30, .52, .64, .74, .79, .83, .87, .93, .97, .99, 1], [.36, .33, .27, .245, .255, .235, .16, .098, .108, .115, .085, .05, .001])
    f1, f2 = r.uniform(0, 6, 2)
    d = .20 * np.clip(1 - Z / .78, 0, 1) ** .7
    rr = raio * (1 + d * (np.sin(7 * T + f1 + np.sin(2 * T + Z)) + .5 * np.sin(15 * T + f2 + 3 * Z)))
    x = rr * np.cos(T); y = rr * np.sin(T) * np.interp(t, [0, .5, .72, .82, 1], [.85, .75, .62, 1.05, 1.15])
    k = np.clip((Z - .72) / .28, 0, 1)
    x = x + k ** 1.3 * r.uniform(-.07, .07); y = y - k ** 1.2 * r.uniform(.05, .13)
    y = y - .03 * np.exp(-((Z - .91) / .03) ** 2) * np.exp(-((np.sin(T) + 1) / .1) ** 2) * 1.6  # vinco do rosto
    g = malha("oco", np.stack([x, y, Z * 1.74 + .02 * np.sin(4 * T + f1) * (1 - Z) ** 4], -1).reshape(-1, 3), grade(nt, nz, True), sudario, True)
    g.location, g.scale, g.rotation_euler = pos, (esc,) * 3, (0, 0, rz)
    ocos.append(g)
    return g


def barco(pos, rz=0.0, esc=1.0, lamp=0):
    nu, nv = 40, 15
    U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
    lar = .62 * (1 - np.abs(U) ** 2.6) + .02
    x, y = U * 2.6, V * lar
    z = .42 * np.abs(V) ** 2.4 + .55 * np.abs(U) ** 3.2 - .10
    g = malha("barco", np.stack([x, y, z], -1).reshape(-1, 3), grade(nu, nv), madeira)
    m = g.modifiers.new("e", "SOLIDIFY"); m.thickness = .05
    for k in (-.9, .1, 1.0):
        caixa("banco", (k, 0, .22), (.22, .95, .04), madeira, g)
    tubo("mastro", [(2.2, 0, .3), (2.35, 0, 1.0), (2.2, 0, 1.55), (1.9, 0, 1.62)], .025, madeira, 8, g)
    if lamp:
        lanterna((1.9, 0, 1.34), 1.1, ferro, chama, g, lamp)
    g.location, g.rotation_euler, g.scale = pos, (0, 0, rz), (esc,) * 3
    return g


def casa(pos, w, d, h, rz=0.0, palafita=1.4, lamp=0, jan=2):
    g = bpy.data.objects.new("casa", None); bpy.context.collection.objects.link(g)
    g.location, g.rotation_euler = pos, (0, 0, rz)
    for x in (-w * .42, 0, w * .42):
        for y in (-d * .4, d * .4):
            tubo("estaca", [(x, y, -.5), (x + rng.normal(0, .05), y, palafita + .1)], .09, madeira, 8, g, semente=3)
    p = palafita
    caixa("piso", (0, -.35, p), (w * 1.18, d + 1.3, .14), madeira, g)
    caixa("corpo", (0, 0, p + h / 2), (w, d, h), parede, g)
    e, t = .35, p + h + w * .55
    A = [(-w / 2 - e, -d / 2 - e, p + h - .2), (w / 2 + e, -d / 2 - e, p + h - .2), (w / 2 + e, d / 2 + e, p + h - .2), (-w / 2 - e, d / 2 + e, p + h - .2), (0, -d / 2 - e, t), (0, d / 2 + e, t)]
    o = malha("teto", A, [(1, 2, 5, 4), (3, 0, 4, 5)], telha, False, g); o.modifiers.new("e", "SOLIDIFY").thickness = .14
    malha("oitao", [(-w / 2, -d / 2, p + h), (w / 2, -d / 2, p + h), (0, -d / 2, t - .15)], [(0, 1, 2)], parede, False, g)
    for k in range(9):  # tábuas
        caixa("ripa", (-w / 2 + w * (k + .5) / 9, -d / 2 - .015, p + h / 2), (.05, .05, h), madeira, g)
    js = []
    for k in range(jan):
        cx = (k - (jan - 1) / 2) * w * .46
        js.append(caixa("janela", (cx, -d / 2 - .03, p + h * .58), (w * .17, .03, h * .34), janela, g))
        caixa("moldura", (cx, -d / 2 - .06, p + h * .58), (.04, .05, h * .36), madeira, g)
        caixa("moldura", (cx, -d / 2 - .06, p + h * .58), (w * .18, .05, .04), madeira, g)
    if lamp:
        lanterna((w / 2 + .1, -d / 2 - .45, p + h * .75), 1.2, ferro, chama, g, lamp)
    if rng.random() < .6:
        caixa("chamine", (w * .24, d * .15, p + h + w * .42), (.5, .5, w * .62), rocha, g)
    return g, js


def noite(k=1.0):
    def m(n, d):
        nu, z = nuvens(n, d)
        b = n.mistura(n.degrau(z, -.02, .5), (.030 * k, .072 * k, .076 * k), (.004 * k, .012 * k, .015 * k))
        return n.mistura(n.conta("MULTIPLY", n.degrau(nu, .45, .75), .6), b, (.016 * k, .040 * k, .043 * k)), 1.0
    mundo(m)


def nevoa(dens, tam=(120, 160, 14), centro=(0, 30, 7), cor=(.55, .8, .8)):
    m, n = material("nevoa")
    v = n("VolumePrincipled", {"Color": cor, "Density": dens, "Anisotropy": .35})
    n("OutputMaterial", {1: v})
    return caixa("nevoa", centro, tam, m)


def acende(v, lampadas):
    forca(chama, 30 * v); forca(janela, 7 * v)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith("lamp"):
            o.data.energy = o.data.get("e", o.data.energy) * v if v else 0
    for o in ocos:
        o.hide_render = v > 0


def guarda_energias():
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith("lamp"):
            o.data["e"] = o.data.energy


def monte_sal(x, y, r, h, k):
    f = np.random.default_rng(k).uniform(0, 6, 3)
    torno("monte", [(r * (1 - t) ** .9 * (1 + .05 * math.sin(9 * t)), h * t) for t in np.linspace(0, 1, 40)], salm, 80, None,
          lambda T, Z, R: R * (1 + .06 * np.sin(3 * T + f[0]) + .04 * np.sin(8 * T + f[1] + Z) + .02 * np.sin(19 * T + 4 * Z))).location = (x, y, -.05)


def chao_sal(agua, **k):
    malha("chao", [(-2000, -80, 0), (2000, -80, 0), (2000, 3000, 0), (-2000, 3000, 0)], [(0, 1, 2, 3)], mat_sal(agua, **k), False)


def dois_estados(nome):
    if nome != "bosque":  # refletores não aparecem espelhados na água
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.name.startswith("area"): o.visible_glossy = False
    guarda_energias()
    acende(0, 0); passe(nome + "-apagado")
    acende(1, 0); passe(nome + "-aceso")


if qual == "alagados":
    camera((0, -13, 1.55), (0.1, 10, 2.9), 27)
    noite(.85); chao_sal(.64)
    casa((3.3, 6.5, 0), 3.6, 4.2, 2.5, .22, 1.7, 260)
    casa((-4.6, 17, 0), 4, 4.2, 2.7, -.2, 1.7, 260)
    # farol de lamparina sobre estacas
    for a in (0, 1, 2, 3):
        x, y = .8 * math.cos(a * TAU / 4 + .8), .8 * math.sin(a * TAU / 4 + .8)
        tubo("perna", [(-.6 + x * 1.5, 11 + y * 1.5, -.5), (-.6 + x * .55, 11 + y * .55, 7.6)], [.12, .08], madeira, 8, semente=a)
    for z in (2.2, 4.4, 6.4):
        caixa("trava", (-.6, 11, z), (2.0 - z * .16, 2.0 - z * .16, .09), madeira, rz=.8)
    lanterna((-.6, 11, 8.45), 5.2, ferro, chama, None, 5200)
    barco((-2.1, -4.6, .08), 1.05, 1.0, 240)
    barco((2.6, -1.2, .08), 2.25, .95)
    barco((-3.8, 4, .08), .5, 1.0, 240)
    for i, (x, y) in enumerate([(-3.4, -7.0), (-1.6, 1.5), (1.1, 3.2), (3.6, -5.2), (-2.6, 8), (1.6, 14), (.6, 22), (-1.6, 30)]):
        poste((x, y, 0), 2.3, .1 * (-1) ** i, (-1) ** i, ferro, madeira, chama, 170 if i % 2 else 0, i)
    for k, (x, y, r, h) in enumerate([(-9, 26, 3.4, 3.0), (7.6, 21, 3, 2.6), (3.4, 30, 3.6, 3.1), (-3.4, 38, 4, 3.4), (12, 36, 4, 3.6), (-15, 42, 4.4, 4)]):
        monte_sal(x, y, r, h, k)
    for k, (x, y, r) in enumerate([(.9, -3.6, .3), (-1.0, -1.0, -.4), (2.0, 1.6, .6), (-3.2, 1.0, 0), (.1, 5.0, .1), (-5.4, 6, .3), (4.6, 3.0, -.5), (1.0, 9, 0)]):
        oco((x, y, -.12), 1.0, r, k)
    luz_area((-14, 26, 22), (0, 4, 1), 9, 6500, (.52, .86, .9))
    luz_area((9, -16, 7), (0, 2, 1), 5, 420, (.5, .82, .85))
    dois_estados("alagados")

elif qual == "candeal":
    camera((-4, -78, 5), (-1.5, 0, 34), 27)
    noite(1.1)
    cidade((0, 0, 0), (rocha, parede, telha, janela), 1.0, 1.25)
    agulha((-34, -26, -6), 26, 12, 90, (rocha, parede, telha, janela), 31)
    agulha((27, -34, -8), 25, 11, 80, (rocha, parede, telha, janela), 40)
    chao_sal(.62)
    # escadaria de aproximação
    for k in range(30):
        caixa("degrau", (-4.5 + 1.2 * math.sin(k * .16), -70 + k * 1.15, .10 + k * .20), (5.4 - k * .06, 1.2, .5 + k * .4), rocha, rz=.12 * math.cos(k * .16))
    for i, (x, y, z) in enumerate([(x, y, .3 + .4 * (y + 70) / 1.15) for x, y in ((-6.4, -66.6), (-1.5, -61.6), (-5.4, -55.6), (-1.0, -50.4), (-5.0, -44.8))]):
        poste((x, y, z), 2.6, .08 * (-1) ** i, 1 if i % 2 == 0 else -1, ferro, madeira, chama, 420, i)
    for k in range(60):  # luz das ruas entre as casas
        a, t = k * 2.4, (k + .5) / 60
        R = 17 * (1 - .84 * t ** .62) + 3.5
        l = bpy.data.lights.new("lamp", "POINT"); l.energy, l.color, l.shadow_soft_size = 900, LAMPIAO, .3
        o = bpy.data.objects.new("lamp", l); bpy.context.collection.objects.link(o); o.location = (R * math.cos(a), R * math.sin(a), t * 66 + 1.5)
    for k, (x, y, z, r) in enumerate([(x, y, .35 + .4 * round((y + 70) / 1.15), r) for x, y, r in ((-4.9, -65.4, .2), (-2.4, -62, -.2), (-4.4, -57.4, .1), (-2.0, -53.9, .3), (-3.6, -49.3, 0), (-1.9, -44.7, -.2), (-3.0, -40.1, .1))]):
        oco((x, y, z), 1.05, r, k + 20)
    luz_area((-60, 40, 90), (0, 0, 30), 30, 90000, (.52, .86, .9))
    luz_area((40, -90, 50), (0, 0, 25), 30, 9000, (.45, .75, .8))
    dois_estados("candeal")

elif qual == "bosque":
    camera((0, -11, 1.5), (0, 8, 3.7), 26)
    noite(.75)
    m, n = material("terra")
    co = n("TexCoord").outputs["Object"]
    r1 = n.ruido(co, .5, 8, .7); r2 = n.ruido(co, 5, 7, .7)
    solo = principled(n, n.mistura(n.degrau(r2, .3, .7), (.020, .024, .023), (.085, .088, .080)), .92, 0, r2, .9, .08)
    poca = principled(n, (.006, .02, .02), .22)
    saida(n, n("MixShader", [n.degrau(r1, .40, .45), poca, solo]))
    N = 160
    X, Y = np.meshgrid(np.linspace(-40, 40, N), np.linspace(-14, 90, N), indexing="ij")
    Z = .10 * np.sin(X * .7 + Y * .3) + .08 * np.sin(Y * 1.1 - X * .5)
    malha("chao", np.stack([X, Y, Z - .1], -1).reshape(-1, 3), grade(N, N), m)

    def arvore(sem):
        r = np.random.default_rng(sem); pts_corda, partes = [], []

        def ramo(p, d, comp, raio, nivel):
            k = 9; pts = [np.array(p)]; d = np.array(d, float)
            for i in range(k):
                d += r.normal(0, .17 + .05 * nivel, 3) + np.array((0, 0, -.05 * nivel if nivel < 3 else .02)); d /= np.linalg.norm(d)
                pts.append(pts[-1] + d * comp / k)
            partes.append(tubo("ramo", pts, np.linspace(raio, raio * .45, k + 1), casca, 9 if nivel < 2 else 5, None, semente=sem + nivel))
            if 1 <= nivel <= 2:
                pts_corda.extend([pts[5], pts[8]])
            if nivel < 4:
                for _ in range(3 if nivel else 6):
                    i = r.integers(4 if nivel == 0 else 3, k + 1)
                    nd = d * .45 + r.normal(0, .75, 3); nd[2] = abs(nd[2]) * .55 + (.05 if nivel else .25); nd /= np.linalg.norm(nd)
                    ramo(pts[i], nd, comp * r.uniform(.42, .66), raio * .45 * (1 - i / k * .3), nivel + 1)
        ramo((0, 0, -.3), (r.normal(0, .08), r.normal(0, .08), 1), 6.6, .34, 0)
        for a in np.linspace(0, TAU, 7)[:-1]:
            a += r.normal(0, .2)
            partes.append(tubo("raiz", suaviza([(.12 * math.cos(a), .12 * math.sin(a), .8), (.4 * math.cos(a), .4 * math.sin(a), .22), (1.1 * math.cos(a + .2), 1.1 * math.sin(a + .2), -.12)], 10), np.linspace(.18, .04, 10), casca, 8, semente=sem))
        bpy.ops.object.select_all(action="DESELECT")
        for o in partes: o.select_set(True)
        bpy.context.view_layer.objects.active = partes[0]
        bpy.ops.object.join()
        return partes[0], pts_corda
    vidro, corda = mat_vidro("vidro", (.70, .95, .90), .03), mat_simples("corda", (.20, .16, .11), .95)
    forma = [(0, 0), (.05, .01), (.10, .10), (.13, .35), (.12, .62), (.165, .86), (.19, 1.0), (.17, 1.10), (.075, 1.17), (.058, 1.22), (.085, 1.28), (.105, 1.37), (.09, 1.46), (.045, 1.52), (.03, 1.56), (0, 1.57)]
    f_ = suaviza(forma, 70); f_[:, 0] = np.clip(f_[:, 0], 0, None)
    corpo = torno("corpo", f_, vidro, 48, None, lambda T, Z, R: R * (1 + .05 * np.sin(2 * T + Z * 2.5) + .02 * np.sin(5 * T - Z * 6)))
    me_corpo = corpo.data; bpy.data.objects.remove(corpo)
    arv = [arvore(k) for k in (3, 14, 27, 41)]
    pos = [(-3.3, -3.6), (3.7, -1.6), (-1.5, 5.5), (2.0, 9.5), (-6.4, 4), (6.6, 6.5), (-4.0, 13), (.3, 18), (5.5, 17), (-8.5, 14), (9.5, 14), (-2.2, 25), (4, 28), (-8, 27), (10, 27), (-13, 21), (14, 22)]
    nluz = 0
    for i, (x, y) in enumerate(pos):
        base, cordas = arv[i % 4]
        o = base if i < 4 else base.copy()
        if i >= 4: bpy.context.collection.objects.link(o)
        a, e = rng.uniform(0, TAU), rng.uniform(.9, 1.25)
        o.location, o.rotation_euler, o.scale = (x, y, 0), (0, 0, a), (e,) * 3
        for q in rng.permutation(len(cordas))[: (9 if i < 5 else 5)]:
            c = cordas[q] * e
            cx, cy, cz = x + c[0] * math.cos(a) - c[1] * math.sin(a), y + c[0] * math.sin(a) + c[1] * math.cos(a), c[2]
            if cz < 3.4 or (abs(cx) < .5 and cy < -3): continue
            L = rng.uniform(.35, max(.4, cz - 2.9))
            v = bpy.data.objects.new("enforcado", me_corpo); bpy.context.collection.objects.link(v)
            k = rng.uniform(.75, 1.05)
            v.location, v.rotation_euler, v.scale = (cx, cy, cz - L - 1.57 * k), (rng.normal(0, .06), rng.normal(0, .06), rng.uniform(0, TAU)), (k,) * 3
            tubo("corda", [(cx, cy, cz), (cx, cy, cz - L)], .012, corda, 5)
            if nluz < 26 and rng.random() < .75:  # brasa presa no peito de vidro
                nluz += 1
                b = torno("brasa", [(0, -.05), (.035, 0), (0, .07)], chama, 10); b.location = (cx, cy, cz - L - .62 * k)
                l = bpy.data.lights.new("lamp", "POINT"); l.energy, l.color, l.shadow_soft_size = 48, LAMPIAO, .05
                lo = bpy.data.objects.new("lamp", l); bpy.context.collection.objects.link(lo); lo.location = (cx, cy - .3, cz - L - .6 * k)
    for i, (x, y) in enumerate([(-1.7, -5.0), (1.5, -.5), (-.9, 4.2), (.9, 12), (-.6, 20)]):
        poste((x, y, 0), 1.7, .08 * (-1) ** i, (-1) ** i, ferro, madeira, chama, 115, i)
    for k, (x, y, r) in enumerate([(.5, -4.2, .2), (-1.9, 1.0, -.2), (1.9, 3.5, .3), (-.2, 7, 0), (3.6, 5.8, -.3), (-3.4, 8.5, .3), (.9, 15, 0)]):
        oco((x, y, -.03), 1.0, r, k + 40)
    nevoa(.0075, (90, 90, 12), (0, 34, 5.5))
    luz_area((-10, 34, 20), (0, 0, 2), 10, 9000, (.52, .88, .9))
    luz_area((12, -14, 14), (0, 2, 3), 8, 500, (.45, .75, .8))
    dois_estados("bosque")

elif qual == "vila":
    camera((0, -30, 2.0), (0, 10, 4.6), 29)
    chao_sal(.60, seco_em=(6, -14, 0), raio=9)
    for i, (x, y, w, d, h, r) in enumerate([(-20, 6, 4.4, 5, 3.0, .15), (-14.2, 2.5, 3.6, 4.2, 2.5, -.08), (-9.2, 7, 4.2, 4.6, 3.8, .10), (-3.6, 3, 3.8, 4.4, 2.6, -.12), (2.2, 8, 4.6, 5, 4.0, .05), (8.0, 3.8, 3.7, 4.2, 2.5, .12), (13.2, 8, 4.3, 5, 3.4, -.1), (18.8, 4, 4.0, 4.4, 2.7, -.2), (-25, 13, 5, 5, 3.4, .1), (25, 12, 5, 5, 3.6, -.1), (-6, 17, 5, 5, 4.5, 0), (7.5, 18, 5, 5, 4.8, 0)]):
        casa((x, y, 0), w, d, h, r, 1.6, 260 if i % 2 == 0 else 0, 2 if w < 4.4 else 3)
    caixa("passarela", (0, -.6, 1.5), (52, 1.5, .12), madeira)
    for x in np.arange(-25, 26, 2.2):
        tubo("est", [(x, -1.2, -.5), (x + rng.normal(0, .04), -1.2, 2.45)], .06, madeira, 7, semente=2)
    for y0 in (2.05, 2.35):
        x = np.arange(-25, 25.1, .55)
        tubo("corrimao", np.stack([x, x * 0 - 1.2, y0 + .05 * np.sin(x * 2.85)], -1), .018, madeira, 5)
    barco((-9.5, -9, .08), .25, 1.1, 260); barco((-3.0, -14.5, .08), -.35, 1.05, 260); barco((11.5, -8.0, .08), 2.8, 1.1, 260); barco((17, -13, .08), .2, 1.0)
    for k, (x, y, r, h) in enumerate([(-34, 40, 6, 5.4), (-15, 44, 5, 4.4), (30, 42, 6, 5), (16, 50, 6, 5.2)]):
        monte_sal(x, y, r, h, k)
    for k in range(17):
        oco((-19 + k * 2.35 + rng.normal(0, .7), -11 + rng.uniform(-6.5, 6.5), -.1), 1.0, rng.normal(0, .3), k + 60)
    luz_area((-30, 36, 30), (0, 4, 1), 14, 20000, (.52, .86, .9))
    lamp = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("lamp")]
    guarda_energias()
    jan = [o for o in bpy.data.objects if o.name.startswith("janela")]
    apag = mat_luz("apagada", 0)

    def estado(nome, prop_jan, lampadas, gente, k=1.0, fogo=None):
        noite(k)
        r = np.random.default_rng(2)
        sel = r.random(len(jan)) < prop_jan
        for o, on in zip(jan, sel): o.data.materials[0] = janela if on else apag
        forca(janela, 3.2); forca(chama, 14 if lampadas else 0)
        for o in lamp: o.data.energy = o.data["e"] * lampadas
        for o in ocos: o.hide_render = not gente
        passe(nome)
    estado("vila-antes", .05, 0, False, .55)
    estado("vila-cumprir", .95, 1.0, False, .55)
    estado("vila-guardar", .12, 0, False, .30)
    # usar o segredo: a vila é tomada; janelas mortas, incêndio ao fundo e os Ocos na água
    for x, y, z, e in ((-9, 12, 4, 2600), (2.5, 14, 5, 3600), (8, 22, 5, 3000), (-6, 22, 5, 3000), (20, 11, 4, 2200)):
        l = bpy.data.lights.new("fogo", "POINT"); l.energy, l.color, l.shadow_soft_size = e, (1.0, .22, .06), 1.0
        o = bpy.data.objects.new("fogo", l); bpy.context.collection.objects.link(o); o.location = (x, y, z)
    nevoa(.0065, (110, 60, 26), (0, 32, 12), (.9, .5, .4))
    for o in bpy.data.objects:  # o refletor frio estouraria na fumaça
        if o.name.startswith("area"): o.data.energy *= .06
    estado("vila-usar", 0, 0, True, .4)

elif qual == "sinos":
    s.render.film_transparent = True
    c = camera((0, -7.2, .62), (0, 0, .62), 150)
    c.data.shift_y = -.081
    luz_area((-3.2, -2.6, 3.0), (0, 0, .5), 1.8, 330, (1.0, .80, .58))
    luz_area((3.4, 2.2, 2.2), (0, 0, .5), 1.6, 420, (.55, .92, .95))
    luz_area((-2.4, 3.2, 1.2), (0, 0, .5), 1.2, 150, (.55, .92, .95))
    mundo(lambda n, d: ((.05, .075, .075, 1), 1.0))
    vig = mat_bronze("vig", .60, (.42, .25, .11), (.07, .25, .22), 9)
    # Brasa: ferro fundido com veios incandescentes
    bra, n = material("bra")
    co = n("TexCoord").outputs["Object"]
    t = n("VectorMath", [co, n("VectorMath", [n("TexNoise", {0: co, 2: 6, 3: 4}).outputs[1], (.22, .22, .22)], op="MULTIPLY")], op="ADD")
    v = n("TexVoronoi", {0: t, 2: 4.2}, feature="DISTANCE_TO_EDGE").outputs[0]
    veio = n.degrau(v, 0.0, .035, 1, 0)
    baixo = n.degrau(n("SeparateXYZ", [co]).outputs[2], .95, .05)
    calor = n.conta("MULTIPLY", n.conta("MULTIPLY", veio, baixo), n.degrau(n.ruido(co, 3.2, 4), .36, .6))
    fino = n.ruido(co, 26, 7, .7)
    ferro2 = principled(n, n.mistura(fino, (.030, .026, .025), (.11, .085, .075)), n.degrau(fino, .3, .7, .35, .7), .85, n.conta("SUBTRACT", fino, n.conta("MULTIPLY", veio, 1.4)), .5, .012)
    em = n("Emission", [n.mistura(calor, (1.0, .10, .01), (1.0, .46, .10)), n.conta("MULTIPLY", calor, 16.0)])
    saida(n, n("AddShader", [ferro2, em]))
    # Murmúrio: sal e vidro
    mur, n = material("mur")
    co = n("TexCoord").outputs["Object"]
    fino = n.ruido(co, 18, 8, .7); gr = n.ruido(n.esticado(co, (5, 5, 1.2)), 1, 7, .65)
    vd = n("BsdfPrincipled", {"Base Color": (.62, .90, .86, 1), "Roughness": .16, "Transmission Weight": .85, "IOR": 1.35, "Normal": n("Bump", {"Strength": .25, "Distance": .01, "Height": fino})})
    sa = principled(n, n.mistura(fino, (.42, .50, .48), (.86, .88, .84)), .8, 0, fino, .8, .02)
    saida(n, n("MixShader", [n.degrau(gr, .44, .56), vd, sa]))
    for nome, m, fr in (("vigilia", vig, "vigília  ·  vigília  ·  vigília  ·"), ("brasa", bra, "brasa  ·  brasa  ·  brasa  ·  brasa  ·"), ("murmurio", mur, "murmúrio  ·  murmúrio  ·")):
        antes = set(bpy.data.objects)
        sino(.56, 1.0, m, None, nome == "brasa", fr, 480, 300, None, False)
        passe("sino-" + nome)
        for o in set(bpy.data.objects) - antes: bpy.data.objects.remove(o)
    b = mat_bronze("bad", .72, (.34, .20, .09), (.07, .25, .22), 9)
    torno("badalo", [(0, -.24), (.045, -.24), (.05, -.17), (.035, -.13), (.06, -.10), (.105, -.03), (.112, .02), (.095, .08), (.045, .13), (.030, .20), (.026, .62), (0, .63)], b, 48)
    passe("badalo")

elif qual == "lanterna":
    s.render.film_transparent = True
    camera((0, -3.2, .02), (0, 0, .055), 200)
    f2 = mat_simples("f2", (.16, .13, .10), .38, .9, 40, .4, .002)
    lanterna((0, 0, 0), 1.0, f2, chama, None, 0)
    forca(chama, 9)
    l = bpy.data.lights.new("lamp", "POINT"); l.energy, l.color, l.shadow_soft_size = 2.2, LAMPIAO, .03
    o = bpy.data.objects.new("lamp", l); bpy.context.collection.objects.link(o)
    luz_area((-1.2, -1.4, 1.2), (0, 0, 0), .5, 26, (.6, .9, .9))
    mundo(lambda n, d: ((.05, .075, .075, 1), 1.0))
    passe("lanterna")
