"""Converte os EXR lineares em texturas para o site. Uso: python fonte/empacota.py (depois de exr_para_npy.py)."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E, S = os.path.join(R, "_trabalho", "exr"), os.path.join(R, "assets", "cena")
os.makedirs(S, exist_ok=True)
le = lambda n: np.load(os.path.join(E, n + ".npy"))[..., :3]
total = 0


def grava(a, nome, larg=None, q=82, **k):
    global total
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    if larg and larg != im.width:
        im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    f = os.path.join(S, nome)
    im.save(f, **({"optimize": True} if nome.endswith("png") else {"quality": q, "method": 6, **k}))
    total += os.path.getsize(f)
    print(f"{nome:28s} {im.size} {os.path.getsize(f) // 1024} KB")


cod = lambda x, esc: np.clip(x / esc, 0, 1) ** (1 / 2.2)


def filme(x, ganho=1.0):
    x = np.maximum(x * ganho, 0)
    return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)


def halo(x, pesos, teto=6.0):
    b = np.minimum(x, teto)
    for s, p in pesos:
        k = 4 if s > 12 else 1
        y = gaussian_filter(b[::k, ::k], (s / k, s / k, 0))
        x = x + p * (y if k == 1 else np.stack([zoom(y[..., c], k, order=1)[:x.shape[0], :x.shape[1]] for c in range(3)], -1))
    return x


def principal(f):
    z = le(f"{f}-noite-prof-0001")[..., 0]
    ceu = z > 5000
    neb = np.where(ceu, 0, 1 - np.exp(-np.maximum(z - 40, 0) / 900))[..., None]
    noite = le(f"{f}-noite") * (1 - neb) + neb * np.array((.018, .047, .050))
    aur = le(f"{f}-aurora") * (1 - neb * .8) + neb * .8 * np.array((1.15, .66, .42))
    aur = halo(aur, ((6, .05), (40, .07), (160, .10)), 9)
    k = 1600 if f == "largo" else 1000
    grava(cod(noite, 1.2), f"{f}-noite.webp", q=93)
    grava(cod(aur, 3.0), f"{f}-aurora.webp", q=92)
    luz = {}
    for n in ("ilca", "postes", "candeal"):
        l = halo(le(f"{f}-{n}") * (1 - neb * .35), ((3, .25), (14, .10), (60, .035)), 5)
        luz[n] = l
        grava(cod(l, 2.5), f"{f}-{n}.webp", k, 90)
    grava(np.where(ceu, 1, le(f"{f}-ceu")[..., 0]), f"{f}-ceu.webp", k, 86)
    nor = le(f"{f}-noite-normal-0001")
    grava(nor * .5 + .5, f"{f}-normal.webp", k, 92)
    grava(cod(le(f"{f}-noite-albedo-0001"), 1), f"{f}-albedo.webp", k, 84)
    grava(np.where(ceu, 1, 1 - np.exp(-(np.maximum(z, 3) - 3) / 28)), f"{f}-prof.png", k)
    grava(filme(noite * .80 + luz["ilca"] * .85 + (luz["postes"] + luz["candeal"]) * 1.1), f"{f}-cartaz.webp", 1920 if f == "largo" else 1000, 80)
    grava(filme(aur, .50), f"{f}-manha.webp", 1920 if f == "largo" else 1000, 80)


for f in ("largo", "alto"):
    principal(f)
for n, a, b in (("alagados", 1.7, 1.75), ("candeal", 2.0, 1.7), ("bosque", 1.25, 1.25)):
    grava(filme(le(n + "-apagado"), a), f"regiao-{n}-apagado.webp", 1100, 87)
    grava(filme(halo(le(n + "-aceso"), ((4, .10), (30, .05))), b), f"regiao-{n}-aceso.webp", 1100, 87)
for n in ("antes", "cumprir", "guardar", "usar"):
    grava(filme(halo(le("vila-" + n), ((4, .10), (30, .05))), 1.9), f"vila-{n}.webp", 2240, 86)
fundo = np.array((.004, .010, .011))
for n, g in (("mudo", 1.25), ("ouvido", 1.25)):
    grava(filme(np.maximum(le("oco-" + n) - fundo, 0), g), f"oco-{n}.webp", 1300, 88)
for n, larg, g in (("sino-vigilia", 700, .8), ("sino-brasa", 700, .9), ("sino-murmurio", 700, .75), ("badalo", 700, .8), ("lanterna", 160, .8)):
    a = np.load(os.path.join(E, n + ".npy"))
    al = np.clip(a[..., 3:4], 0, 1)
    grava(np.concatenate([filme(a[..., :3] / np.maximum(al, 1e-3), g), al], -1), n + ".webp", larg, 84)
print("total", total // 1024, "KB")
