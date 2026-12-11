"""Topología lógica de la RNP en formato pizarra (core en malla, AG alrededor, DIS afuera, nube con costos 1/10).
Se genera desde rnp_data.py: los mismos nodos y enlaces del mapa físico y del GNS3."""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch, Arc
from matplotlib.lines import Line2D
import numpy as np
from rnp_data import *

for f in fm.findSystemFonts():
    if "Inter" in f and "Display" not in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Inter"})
NAVY, RED, PURPLE, GREEN, ORANGE, GREY, INK = "#0B2545", "#D7263D", "#8E44AD", "#2E9E44", "#F28C28", "#8A94A6", "#1B1F24"
ZONE = {"Norte": "#1F6FEB", "Centro": "#13A89E", "Sur": "#E07B00"}
RING_C = ["#1F6FEB", "#13A89E", "#8E44AD", "#D7263D", "#F28C28", "#2E9E44"]

# Core en escalera (como C1..C6 de la pizarra): columna costa y columna sierra/selva
P = {"Piura": (4.0, 9.0), "Chiclayo": (4.0, 7.5), "Trujillo": (4.0, 6.0), "Lima": (4.0, 4.5), "Arequipa": (4.0, 3.0),
     "Tarapoto": (7.0, 9.0), "Cajamarca": (7.0, 7.5), "Huancayo": (7.0, 6.0), "Cusco": (7.0, 4.5), "Puno": (7.0, 3.0)}
# Ajuste: Huancayo debe quedar al lado de Lima (enlace doble) -> fila de Lima; Cusco/Puno abajo
P.update({"Huancayo": (7.0, 5.4), "Cusco": (7.0, 3.9), "Puno": (7.0, 2.4), "Arequipa": (4.0, 2.4), "Lima": (4.0, 4.5)})
CX, CY = 5.5, 5.7

fig, ax = plt.subplots(figsize=(16, 12.0)); ax.set_xlim(-4.2, 12.6); ax.set_ylim(-2.3, 11.0); ax.set_aspect("equal"); ax.axis("off")

def box(x, y, t, fc, w=1.25, h=.5, fs=9, tc="white", ec="white"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=.02,rounding_size=.12", fc=fc, ec=ec, lw=1.5, zorder=6))
    ax.text(x, y, t, color=tc, fontsize=fs, weight="bold", ha="center", va="center", zorder=7)

def line(p, q, c, lw=2, ls="-", z=2, off=0.0, alpha=1):
    if off:
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ox, oy = -dy / L * off, dx / L * off
        p, q = (p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy)
    ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, ls=ls, zorder=z, alpha=alpha, solid_capstyle="round")

# ---- enlaces core (de CORE_LINKS; los pares repetidos = enlace doble ||) ----
pairs = {}
for a, b, km, ruta, tag in CORE_LINKS: pairs.setdefault(tuple(sorted((a, b))), []).append((km, ruta, tag))
SHORT = {("Lima", "Trujillo"): "costa | sierra", ("Huancayo", "Lima"): "C. Central | Yauyos", ("Arequipa", "Cusco"): "Juliaca | Espinar",
         ("Huancayo", "Tarapoto"): "vía Huánuco", ("Cusco", "Huancayo"): "vía Ayacucho", ("Arequipa", "Lima"): "vía Cañete–Ica"}
for (a, b), ls_ in pairs.items():
    p, q = P[a], P[b]
    if (a, b) == ("Huancayo", "Tarapoto"):  # va por el costado derecho (ruta nueva, punteada en la pizarra)
        xs = [p[0], 8.3, 8.3, q[0]]; ys = [p[1], p[1] + .4, q[1] - .4, q[1]]
        ax.plot(xs, ys, color=NAVY, lw=2.6, ls=(0, (4, 2)), zorder=2)
        ax.text(8.15, 6.45, "vía Huánuco\n(ruta nueva)", fontsize=8, color=NAVY, va="center", ha="right", zorder=8, bbox=dict(boxstyle="round,pad=.15", fc="white", ec="none", alpha=.9))
        continue
    if len(ls_) == 2:
        line(p, q, NAVY, 2.4, off=.07); line(p, q, NAVY, 2.4, off=-.07)
    else:
        line(p, q, NAVY, 2.6)
    if (a, b) in SHORT and (a, b) != ("Huancayo", "Tarapoto"):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        ax.text(mx + (.12 if p[0] != q[0] else .15), my + (.18 if p[1] == q[1] else 0), SHORT[(a, b)], fontsize=7.5, color=NAVY,
                ha="left" if p[0] == q[0] else "center", va="center", zorder=8,
                bbox=dict(boxstyle="round,pad=.15", fc="white", ec="none", alpha=.9))
# lambda exprés Lima–Chiclayo: viaja sobre la fibra costera (por Trujillo) -> se dibuja pegada a esa fibra
p, q = P["Lima"], P["Chiclayo"]
t = np.linspace(0, 1, 50); xs = p[0] - .55 * np.sin(np.pi * t); ys = p[1] + (q[1] - p[1]) * t
ax.plot(xs, ys, color=PURPLE, lw=1.8, ls=(0, (1, 1)), zorder=2)
ax.text(3.0, 6.0, "lambda\nexprés", fontsize=7.3, color=PURPLE, ha="right", va="center")

# ---- anillos (flechas circulares de la pizarra) ----
def ring(x, y, label, c):
    ax.add_patch(Arc((x, y), .62, .62, theta1=30, theta2=330, color=c, lw=2.2, zorder=3))
    a = math.radians(330); ax.annotate("", xy=(x + .31 * math.cos(a) + .02, y + .31 * math.sin(a) + .09), xytext=(x + .31 * math.cos(a), y + .31 * math.sin(a)),
                                       arrowprops=dict(arrowstyle="-|>", color=c, lw=2), zorder=3)
    ax.text(x, y, label, fontsize=8, weight="bold", color=c, ha="center", va="center", zorder=4)
for k, (name, xy) in enumerate([("A1", (3.65, 5.25)), ("A2", (5.5, 7.5)), ("A3", (5.0, 8.55)), ("A4", (6.1, 6.15)), ("A5", (5.5, 3.9)), ("A6", (6.2, 2.85))]):
    ring(*xy, name, RING_C[k])

# ---- nodos core ----
for c, (x, y) in P.items():
    box(x, y, f"{CODE[c]}-CR\n{c}", RED if c == "Lima" else NAVY, w=1.35, h=.62, fs=8.5)

# ---- agregación a los costados (como AG1..AG5 de la pizarra), cada una con sus 2 subidas reales ----
ZN = {"Norte": ["Piura", "Chiclayo", "Trujillo", "Cajamarca", "Chachapoyas", "Moyobamba"],
      "Centro": ["Lima", "Huaraz", "Huánuco", "Cerro de Pasco", "Huancayo", "Huancavelica", "Ica", "Pucallpa"]}
def zone(c): return next((z for z, l in ZN.items() if c in l), "Sur")
LEFT = {"Piura", "Chiclayo", "Trujillo", "Lima", "Arequipa"}
side = {"L": [], "R": []}
for (c, a_, b_, div, det) in AGG:
    s_ = "L" if (a_ in LEFT and b_ in LEFT) or (a_ in LEFT and c in ("Arequipa", "Lima")) else ("R" if not (a_ in LEFT and b_ in LEFT) else "L")
    if a_ in LEFT and b_ in LEFT: s_ = "L"
    elif a_ not in LEFT and b_ not in LEFT: s_ = "R"
    else: s_ = "L" if a_ in LEFT else "R"
    side[s_].append([(P[a_][1] + P[b_][1]) / 2, c, a_, b_, div])
def spread(lst, lo, hi, gap, banned=()):
    lst.sort(key=lambda t: -t[0]); ys = []
    y = hi
    for t in lst:
        want = min(t[0] + .25, y)
        while any(b0 <= want <= b1 for b0, b1 in banned): want -= .05
        ys.append(want); y = want - gap
    if ys and ys[-1] < lo:  # comprimir si se sale
        k = (hi - lo) / (hi - ys[-1]); ys = [hi - (hi - v) * k for v in ys]
    return ys
AGP = {}
for s_, x in (("L", 1.35), ("R", 9.75)):
    ys = spread(side[s_], 0.9, 10.2, .62 if s_ == "L" else .6, banned=((8.95, 9.55), (4.35, 4.95)) if s_ == "L" else ())
    for (ym, c, a_, b_, div), y in zip(side[s_], ys):
        AGP[c] = (x, y); zc = ZONE[zone(c)]
        line((x, y), P[a_], zc, 1.5, "-", z=1, alpha=.85)
        line((x, y), P[b_], zc if div else RED, 1.5, (0, (4, 2)), z=1, alpha=.85)
        box(x, y, c, "white", w=1.7, h=.44, fs=8, tc=zc, ec=zc); ax.patches[-1].set_linewidth(2.2)

# ---- distribución (rojo, como DIS 0 / DIS D / DIS 1): ejemplos reales con 2 subidas a 2 AG distintas ----
DIS = [("Cañete", ("Lima", "Ica"), None), ("Jaén", ("Cajamarca", "Chachapoyas"), None), ("Juliaca", ("Puno", "Arequipa"), (5.5, 0.55))]
for d, (g1, g2), pos in DIS:
    if pos is None:
        x = AGP[g1][0] + (-1.9 if AGP[g1][0] < 5 else 1.9); y = (AGP[g1][1] + AGP[g2][1]) / 2
    else:
        x, y = pos
    for g in (g1, g2):
        ax.annotate("", xy=AGP[g], xytext=(x, y), arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.7, shrinkA=16, shrinkB=16), zorder=5)
    box(x, y, f"DIS {d}", RED, w=1.45, h=.44, fs=8)

# ---- Internet: nube conectada a 2 nodos core (costo 1 principal / costo 10 respaldo) ----
cl = (-2.7, 7.0)
for dx, dy, r in ((-.6, 0, .55), (0, .25, .7), (.6, 0, .55), (0, -.2, .6)):
    ax.add_patch(Ellipse((cl[0] + dx, cl[1] + dy), 2 * r * 1.3, 2 * r * .85, fc="#EADCF3", ec="none", zorder=1))
ax.text(cl[0], cl[1] + .05, "INTERNET", fontsize=11, weight="bold", color=PURPLE, ha="center", va="center", zorder=2)
M, L_ = (-0.75, 9.25), (-0.75, 4.65)
box(*M, "MAN-IGW\nMáncora", PURPLE, w=1.2, h=.55, fs=7.8); box(*L_, "LUR-IGW\nLurín", PURPLE, w=1.2, h=.55, fs=7.8)
ax.plot([cl[0] + .3, L_[0]], [cl[1] - .6, L_[1] + .28], color=GREEN, lw=3.4, zorder=1)
ax.plot([L_[0] + .6, P["Lima"][0] - .68], [L_[1], P["Lima"][1]], color=GREEN, lw=3.4, zorder=1)
ax.plot([cl[0] + .3, M[0]], [cl[1] + .65, M[1] - .28], color=ORANGE, lw=2.8, ls=(0, (5, 2)), zorder=1)
ax.plot([M[0] + .6, P["Piura"][0] - .68], [M[1], P["Piura"][1]], color=ORANGE, lw=2.8, ls=(0, (5, 2)), zorder=1)
ax.text(-2.05, 5.5, "1", fontsize=18, weight="bold", color=GREEN); ax.text(-2.25, 8.2, "10", fontsize=18, weight="bold", color=ORANGE)

# ---- leyenda didáctica ----
leg = [Line2D([], [], marker="s", ls="", mfc=NAVY, mec="white", ms=13, label="Nodo core (10)"),
       Line2D([], [], marker="s", ls="", mfc=RED, mec="white", ms=13, label="Lima: nodo central y NOC"),
       Line2D([], [], color=NAVY, lw=2.6, label="Enlace core 100G (X = cruce de la malla)"),
       Line2D([], [], color=NAVY, lw=1.2, label="|| Enlace doble por 2 rutas físicas"),
       Line2D([], [], color=NAVY, lw=2.4, ls=(0, (4, 2)), label="Ruta nueva Tarapoto–Huánuco–Huancayo"),
       Line2D([], [], color=PURPLE, lw=1.8, ls=(0, (1, 1)), label="Lambda exprés LIM–CIX sobre fibra costera"),
       Line2D([], [], marker="o", ls="", mfc="white", mec=RING_C[3], mew=2, ms=12, label="↻ A1–A6: anillos del core"),
       Line2D([], [], marker="s", ls="", mfc="white", mec=ZONE["Norte"], mew=2, ms=12, label="Agregación Norte"),
       Line2D([], [], marker="s", ls="", mfc="white", mec=ZONE["Centro"], mew=2, ms=12, label="Agregación Centro"),
       Line2D([], [], marker="s", ls="", mfc="white", mec=ZONE["Sur"], mew=2, ms=12, label="Agregación Sur"),
       Line2D([], [], color=GREY, lw=1.4, label="Subida 1 (continua) / subida 2 (punteada)"),
       Line2D([], [], color=RED, lw=1.4, ls=(0, (4, 2)), label="Subida con tramo compartido (SLA 99,9 %)"),
       Line2D([], [], marker="s", ls="", mfc=RED, mec="white", ms=12, label="Distribución: 2 subidas a 2 AG"),
       Line2D([], [], color=GREEN, lw=3.2, label="Internet principal (costo 1)"),
       Line2D([], [], color=ORANGE, lw=2.6, ls=(0, (5, 2)), label="Internet respaldo (costo 10)")]
ax.legend(handles=leg, loc="lower center", bbox_to_anchor=(.5, -.01), fontsize=9, ncol=3, frameon=True, framealpha=.97, borderpad=.8)
ax.text(-4.1, 10.95, "Topología lógica de la RNP en formato pizarra (coincide con la topología física)", fontsize=16, weight="bold", color=INK, va="top")
ax.text(-4.1, 10.45, "Mismos 10 nodos core, 17 enlaces y 22 agregaciones del mapa físico y del laboratorio GNS3", fontsize=11, color=GREY, va="top")
out = sys.argv[1]
fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="white"); print("ok", out)
