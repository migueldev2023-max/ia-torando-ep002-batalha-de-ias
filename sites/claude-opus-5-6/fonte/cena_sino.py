"""Cena principal: o sino sem badalo sobre os Alagados de Sal, em camadas de luz separadas.
blender -b -P fonte/cena_sino.py -- <largo|alto> [previa]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

arg = sys.argv[sys.argv.index("--") + 1:]
fmt, previa = arg[0], "previa" in arg
largo = fmt == "largo"
W, H = (2560, 1440) if largo else (1170, 2080)
if previa:
    W, H = W // 2, H // 2
s = nova(W, H, 48 if previa else 220)
if largo:
    camera((0, -36, 1.25), lente=30, shift=(-0.18, 0.152))
else:
    camera((0, -36, 1.25), lente=34, shift=(0, -0.04))

bronze = mat_bronze()
ferro = mat_simples("ferro", (0.075, 0.07, 0.065), .45, .9, 14, .4, .01)
elo = mat_simples("elo", (0.10, 0.085, 0.075), .6, .8, 5, .6, .06)
madeira = mat_simples("madeira", (0.10, 0.08, 0.065), .9, 0, 18, .7, .02)
pano = mat_simples("pano", (0.060, 0.050, 0.050), .95, 0, 30, .35, .008)
rocha = mat_simples("rocha", (0.07, 0.09, 0.09), .95, 0, .25, .8, 1.5)
parede = mat_simples("parede", (0.15, 0.15, 0.14), .95, 0, .4, .3, .1)
telha = mat_simples("telha", (0.055, 0.06, 0.065), .9, 0, 1.0, .5, .15)
chama_i = mat_luz("chama_i", 0)
chama_p = mat_luz("chama_p", 0)
janela = mat_luz("janela", 0)

LABIO = 4.35
bell = bpy.data.objects.new("bell", None)
bpy.context.collection.objects.link(bell)
bell.location = (0, 0, LABIO)
sino(mat=bronze, dentro=mat_bronze("bojo", .66, (.20, .115, .06), (.10, .15, .12)), frase="Chamo os vivos  ·  choro os mortos  ·  quebro a noite  ·", pai=bell)
corrente(LABIO + 12 * 1.10, 18, mat=elo)

IL = (-1.55, -15.5, 0) if largo else (-1.35, -17.5, 0)
malha("chao", [(-3000, -60, 0), (3000, -60, 0), (3000, 5000, 0), (-3000, 5000, 0)], [(0, 1, 2, 3)], mat_sal(0.50, (IL[0] + 1.5, IL[1] - 6, 0), 11), False)

fig = ilca(IL, 1.12, 0.10, (pano, ferro, madeira), chama_i, 1)
if largo:
    postes = [(-7.2, -9, 2.6, .12, 1), (-8.2, 8, 2.6, -.1, -1), (-9.4, 27, 2.6, .1, 1), (9.4, -14, 2.7, .22, -1), (8.9, 14, 2.6, -.1, 1), (-13, 48, 2.6, .05, 1), (12, 44, 2.6, .1, -1), (-9, 90, 2.6, .0, 1), (17, 85, 2.6, .0, 1)]
    cid = (150, 600, 0)
else:
    postes = [(-5.3, -10, 2.6, -.12, 1), (5.9, 2, 2.6, .1, -1), (-7.4, 18, 2.6, .1, 1), (8.6, 36, 2.6, -.1, 1), (-10, 55, 2.6, .05, 1), (13, 80, 2.6, 0, 1)]
    cid = (122, 600, 0)
for i, (x, y, h, inc, l) in enumerate(postes):
    poste((x, y, 0), h, inc, l, ferro, madeira, chama_p, 1, i + 5)
cidade(cid, (rocha, parede, telha, janela), .85)
# serras baixas para o horizonte não ser uma régua
rng = np.random.default_rng(4)
for k in range(3):
    x = np.linspace(-4200, 4200, 240)
    hh = sum(rng.uniform(.3, 1) * np.sin(x / rng.uniform(60, 420) + rng.uniform(0, 6)) for _ in range(9))
    hh = np.clip(hh * (4 + 3 * k) + 6 + 5 * k, 0, None)
    v = np.concatenate([np.stack([x, x * 0 + 1300 + 500 * k, x * 0 - 1], -1), np.stack([x, x * 0 + 1300 + 500 * k, hh], -1)])
    i = np.arange(239)
    malha("serra", v, np.stack([i, i + 1, i + 241, i + 240], -1), rocha, False)

# a manhã traz pássaros; na noite eles não existem
bando = []
rb = np.random.default_rng(11)
for k in range(17):
    e = rb.uniform(.05, .75)
    c = np.array((-26 + k * .9 + rb.normal(0, 2.2), 60 + rb.uniform(-9, 9), 17 + k * .45 + rb.normal(0, 1.3)))
    b = [(-1.0, .1, e * .9), (-.45, .12, e), (0, .25, 0), (.45, .12, e), (1.0, .1, e * .9), (.4, -.12, e * .92), (0, -.5, 0), (-.4, -.12, e * .92)]
    r = rb.uniform(-.5, .5); g = .62
    o = malha("ave", [c + g * np.array((x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r), z)) for x, y, z in b], [(0, 1, 7), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)], ferro, False)
    o.hide_render = True
    bando.append(o)

# o contraluz frio que recorta o sino na noite
fundo = luz_area((-26, 30, 30), (0, 0, 10), 16, 0, (.50, .86, .88))
frente = luz_area((-22, -34, 26), (0, 0, 9), 14, 0, (.42, .72, .76))
bojo = bpy.data.lights.new("bojo", "POINT")  # luz da lanterna dela subindo pelo oco do sino
bojo.color, bojo.shadow_soft_size = LAMPIAO, .5
bo = bpy.data.objects.new("bojo", bojo); bpy.context.collection.objects.link(bo)
bo.location = (-1.2, -2.2, 3.4)
bo.visible_glossy = False
sl = bpy.data.lights.new("sol", "SUN")
sl.angle, sl.color, sl.energy = math.radians(2.2), (1.0, .60, .34), 0
so = bpy.data.objects.new("sol", sl); bpy.context.collection.objects.link(so)
so.rotation_euler = (math.radians(-(90 - 4.4)), 0, 0)

lamps_i = [o.data for o in fig.children_recursive if o.type == "LIGHT"]
lamps_p = [o.data for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("lamp") and o.data not in lamps_i]


def forca(m, v):
    m.node_tree.nodes["Emission"].inputs[1].default_value = v


def luzes(i=0, p=0, j=0, area=0, sol=0):
    forca(chama_i, 34 * i); forca(chama_p, 34 * p); forca(janela, 9 * j)
    for l in lamps_i: l.energy = 620 * i
    for l in lamps_p: l.energy = 380 * p
    bojo.energy = 1500 * i
    fundo.data.energy, frente.data.energy, sl.energy = 26000 * area, 2600 * area, 3.4 * sol


def ceu_noite(n, d):
    nu, z = nuvens(n, d)
    base = n.mistura(n.degrau(z, -0.02, 0.55), (0.020, 0.050, 0.053), (0.0030, 0.0085, 0.0105))
    alvo = n("VectorMath", [d, (0.0, 0.952, 0.306)], op="DOT_PRODUCT").outputs["Value"]
    halo = n.degrau(alvo, 0.90, 1.0)
    base = n.mistura(n.conta("MULTIPLY", halo, .75), base, (0.026, 0.084, 0.086))
    return n.mistura(n.conta("MULTIPLY", n.degrau(nu, .45, .75), .55), base, (0.010, 0.026, 0.028)), 1.0


SOL = (0.0, math.cos(0.052), math.sin(0.052))


def ceu_aurora(n, d):
    nu, z = nuvens(n, d, 2.2, 3.4)
    a = n("VectorMath", [d, SOL], op="DOT_PRODUCT").outputs["Value"]
    base = n.mistura(n.degrau(z, -.02, .16), (1.15, .60, .36), (.92, .62, .52))
    base = n.mistura(n.degrau(z, .08, .62), base, (.26, .43, .47))
    base = n.mistura(n.conta("MULTIPLY", n.degrau(a, .80, 1.0), .85), base, (1.9, 1.02, .52))
    base = n.mistura(n.conta("MULTIPLY", n.degrau(nu, .46, .68), .62), base, n.mistura(n.degrau(a, .6, 1.0), (.78, .42, .40), (2.1, .98, .56)))
    return n.mistura(n.degrau(a, math.cos(.0315), math.cos(.0300)), base, (15, 10.5, 6.2)), 1.0


preto = lambda n, d: ((0, 0, 0, 1), 0.0)
branco = lambda n, d: ((1, 1, 1, 1), 1.0)
for o in fig.children_recursive:  # Ilca perdeu a sombra: nenhuma luz da noite a projeta
    o.visible_shadow = False
quais = [a for a in arg if a in ("noite", "ilca", "postes", "candeal", "ceu", "aurora")] or ["noite", "ilca", "postes", "candeal", "ceu", "aurora"]

if "noite" in quais:
    mundo(ceu_noite); luzes(area=1)
    passe(f"{fmt}-noite", dados=True)
for nome, kw in (("ilca", {"i": 1}), ("postes", {"p": 1}), ("candeal", {"j": 1})):
    if nome in quais:
        mundo(preto); luzes(**kw)
        passe(f"{fmt}-{nome}")
if "ceu" in quais:  # quanto do céu cada ponto do chão reflete
    mundo(branco); luzes()
    difusos = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in difusos: o.visible_diffuse = o.visible_diffuse
    bpy.context.scene.cycles.diffuse_bounces = 0
    bpy.context.scene.world.cycles_visibility.diffuse = False
    passe(f"{fmt}-ceu")
    bpy.context.scene.cycles.diffuse_bounces = 4
if "aurora" in quais:  # só agora Ilca volta a ter sombra: a do sol
    mundo(ceu_aurora); luzes(sol=1)
    for o in bando: o.hide_render = False
    for o in fig.children_recursive: o.visible_shadow = True
    passe(f"{fmt}-aurora")
