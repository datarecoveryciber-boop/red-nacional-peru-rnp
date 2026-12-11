"""Figuras del Avance 1 v2 de la RNP (PNG, 200 dpi). Uso: rnp_figs.py <outdir> <rnp_lab_plan.json>"""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Polygon, Circle, Ellipse
from matplotlib.lines import Line2D
import numpy as np
from rnp_data import *

for f in fm.findSystemFonts():
    if "Inter" in f and "Display" not in f: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Inter", "font.size": 10})
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
NAVY, BLUE, TEAL, RED, ORANGE, GREEN, GREY, INK, PURPLE = "#0B2545", "#1F6FEB", "#13A89E", "#D7263D", "#F28C28", "#2E9E44", "#8A94A6", "#1B1F24", "#8E44AD"
RING_C = ["#1F6FEB", "#13A89E", "#8E44AD", "#D7263D", "#F28C28", "#2E9E44"]
PERU = [(-80.3,-3.4),(-81.1,-4.0),(-81.33,-4.67),(-81.2,-5.2),(-80.9,-5.8),(-79.9,-6.9),(-79.4,-7.8),(-78.6,-9.0),
        (-77.9,-10.3),(-77.2,-11.6),(-76.6,-12.6),(-76.2,-13.4),(-75.6,-14.6),(-75.0,-15.4),(-74.0,-15.9),(-72.5,-16.8),
        (-71.4,-17.5),(-70.4,-18.35),(-69.9,-17.6),(-69.5,-17.2),(-69.0,-16.4),(-68.9,-16.0),(-69.2,-15.3),(-68.8,-13.4),
        (-68.7,-12.5),(-69.57,-10.95),(-70.5,-11.0),(-70.6,-9.5),(-72.2,-10.0),(-72.9,-9.4),(-73.2,-9.0),(-74.0,-7.6),
        (-73.7,-6.8),(-73.0,-5.0),(-72.0,-4.4),(-69.95,-4.2),(-70.7,-3.8),(-72.0,-2.4),(-73.6,-1.3),(-75.2,-0.05),
        (-75.6,-0.6),(-75.4,-1.6),(-76.6,-2.6),(-77.8,-2.9),(-78.4,-3.6),(-79.0,-4.9),(-79.4,-4.5),(-80.0,-4.4)]

def peru(ax, alpha=1):
    ax.add_patch(Polygon(PERU, closed=True, fc="#EEF3F8", ec="#B7C4D6", lw=1.2, zorder=0, alpha=alpha))
    ax.set_aspect("equal"); ax.axis("off")
def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white"); plt.close(fig)
def seg(ax, a, b, off=0.0, **kw):
    (x1, y1), (x2, y2) = CITY[a], CITY[b]
    if off:
        dx, dy = x2 - x1, y2 - y1; n = (dx * dx + dy * dy) ** .5; ox, oy = -dy / n * off, dx / n * off
        x1, x2, y1, y2 = x1 + ox, x2 + ox, y1 + oy, y2 + oy
    ax.plot([x1, x2], [y1, y2], **kw)
VIA_PTS = {("Lima", "Trujillo", "a"): ["Huacho"], ("Lima", "Trujillo", "b"): ["Huaraz"], ("Tarapoto", "Huancayo", ""): ["Huánuco"],
           ("Huancayo", "Cusco", ""): ["Ayacucho"], ("Lima", "Arequipa", ""): ["Cañete", "Ica"], ("Lima", "Huancayo", "b"): ["Cañete"]}
def path(a, b, tag):
    return [a] + VIA_PTS.get((a, b, tag), []) + [b]

# ---------- Fig 1: topología física ----------
fig, ax = plt.subplots(figsize=(8.2, 10)); peru(ax)
ALLP = {**CITY, **WAY}
for (a, b, km, ruta, tag), pts in zip(CORE_LINKS, ROUTE):
    off = .06 if tag == "b" else (-.06 if tag == "a" else 0)
    xs = [ALLP[p][0] + off for p in pts]; ys = [ALLP[p][1] + off for p in pts]
    ls = (0, (3, 1.5)) if (a, b) == ("Tarapoto", "Huancayo") else "-"
    ax.plot(xs, ys, color=NAVY, lw=3.2, zorder=2, solid_capstyle="round", ls=ls)
for pts in EXPRESS_ROUTE:
    ax.plot([ALLP[p][0] - .2 for p in pts], [ALLP[p][1] - .05 for p in pts], color=PURPLE, lw=1.8, ls=(0, (1, 1)), zorder=3)
for (c, a, b, div, _) in AGG:
    for core, ls in ((a, "-"), (b, "--")):
        if c == core: continue
        seg(ax, c, core, color=GREEN if div else ORANGE, lw=1.2, ls=ls, zorder=1, alpha=.85)
for ig, core in (("Lurín", "Lima"), ("Máncora", "Piura")):
    seg(ax, ig, core, color=PURPLE, lw=2.5, zorder=2)
LBL = {"Chiclayo": (-1.75, .05), "Lima": (-1.2, .3), "Arequipa": (-1.0, -.75), "Piura": (-1.15, -.45), "Trujillo": (-1.55, -.2),
       "Cajamarca": (.32, -.45), "Tarapoto": (.35, .15)}
for c, (x, y) in CITY.items():
    if c in CORE:
        ax.add_patch(Circle((x, y), .28, fc=RED if c == "Lima" else NAVY, ec="white", lw=2, zorder=5))
        ox, oy = LBL.get(c, (.38, .12)); ax.text(x + ox, y + oy, c, fontsize=10.5, weight="bold", color=INK, zorder=6)
    elif c in ("Lurín", "Máncora"):
        ax.add_patch(Circle((x, y - (.25 if c == "Lurín" else 0)), .2, fc=PURPLE, ec="white", lw=1.5, zorder=5))
        ax.text(x - .35, y - (.7 if c == "Lurín" else -.25), f"PoP {c}\n(Internet{' + NAP' if c == 'Lurín' else ' SAm-1'})",
                fontsize=8.2, color=PURPLE, weight="bold", ha="right", zorder=6)
    elif c in ("Huacho", "Cañete", "Ica_"):
        ax.add_patch(Circle((x, y), .09, fc=GREY, ec="white", lw=1, zorder=4)); ax.text(x - .2, y, c, fontsize=7.5, color=GREY, ha="right", va="center")
    else:
        ax.add_patch(Circle((x, y), .14, fc="white", ec=GREEN, lw=1.8, zorder=4))
        ax.text(x + .22, y - .1, c, fontsize=8, color="#3D4756", zorder=6)
RPOS = [(-79.2, -10.6), (-77.6, -7.2), (-79.0, -5.6), (-75.6, -8.6), (-74.2, -13.8), (-71.1, -15.0)]
for k, (name, _) in enumerate(RINGS):
    ax.text(*RPOS[k], name.split()[0], fontsize=9, weight="bold", color="white", ha="center", va="center", zorder=7,
            bbox=dict(boxstyle="round,pad=.25", fc=RING_C[k], ec="none"))
leg = [Line2D([], [], marker="o", ls="", mfc=NAVY, mec="white", ms=12, label="Nodo Core (10)"),
       Line2D([], [], marker="o", ls="", mfc=RED, mec="white", ms=12, label="Nodo Central Lima (NOC)"),
       Line2D([], [], marker="o", ls="", mfc="white", mec=GREEN, ms=8, label="Nodo de Agregación (22)"),
       Line2D([], [], marker="o", ls="", mfc=PURPLE, mec="white", ms=9, label="PoP de Internet (Lurín y Máncora)"),
       Line2D([], [], color=NAVY, lw=3, label="Enlace Core ≥100 Gbit/s (DWDM)"),
       Line2D([], [], color=NAVY, lw=2, ls=(0, (3, 1.5)), label="Ruta nueva Tarapoto–Huánuco–Huancayo"),
       Line2D([], [], color=PURPLE, lw=1.8, ls=(0, (1, 1)), label="Lambda exprés Lima–Chiclayo"),
       Line2D([], [], color=GREEN, lw=1.2, label="Doble subida con rutas diversas"),
       Line2D([], [], color=ORANGE, lw=1.2, label="Doble subida con tramo común")]
ax.legend(handles=leg, loc="lower left", fontsize=8, frameon=True, framealpha=.95)
ax.set_xlim(-82.6, -68.2); ax.set_ylim(-18.8, -3.2)
ax.set_title("Topología física de la RNP: 10 nodos core, 6 anillos y 22 nodos de agregación", fontsize=12.5, weight="bold", loc="left")
save(fig, "fig1_topologia_fisica.png")

# ---------- Fig 2: anillos ----------
fig, axs = plt.subplots(2, 3, figsize=(12, 7.2))
for k, ((name, nodes), ax) in enumerate(zip(RINGS, axs.flat)):
    peru(ax, alpha=.55); cyc = nodes + [nodes[0]]
    ax.plot([CITY[n][0] for n in cyc], [CITY[n][1] for n in cyc], color=RING_C[k], lw=3.5, solid_capstyle="round")
    for n in nodes:
        x, y = CITY[n]; core = n in CORE
        ax.add_patch(Circle((x, y), .35 if core else .2, fc=(RED if n == "Lima" else RING_C[k]) if core else "white", ec=RING_C[k] if not core else "white", lw=2, zorder=5))
        L = {"Chiclayo": (-.5, .1, "right"), "Lima": (-.5, 0, "right"), "Arequipa": (0, -.8, "center"), "Ica": (-.4, -.2, "right"),
             "Huacho": (-.4, 0, "right"), "Cañete": (-.4, -.1, "right"), "Piura": (-.5, 0, "right"), "Trujillo": (-.5, 0, "right")}
        ox, oy, ha = L.get(n, (.45, 0, "left"))
        ax.text(x + ox, y + oy, n, fontsize=9 if core else 8, weight="bold" if core else "normal", va="center", ha=ha)
    ax.set_xlim(-82.6, -68.2); ax.set_ylim(-18.8, -3.2)
    ax.set_title(name, fontsize=11, weight="bold", color=RING_C[k])
fig.suptitle("Los 6 anillos de la Red Core (círculos blancos: ciudades por donde pasa la fibra)", fontsize=13, weight="bold", x=.02, ha="left")
fig.tight_layout(); save(fig, "fig2_anillos.png")

# ---------- Fig 3: HLD jerárquico con doble conexión (modelo de la pizarra) ----------
fig, ax = plt.subplots(figsize=(13.6, 7.2)); ax.set_xlim(0, 13.6); ax.set_ylim(0, 7.4); ax.axis("off")
def node(x, y, t, c, w=1.25, h=.55, fs=9.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=.02,rounding_size=.12", fc=c, ec="white", lw=1.5, zorder=4))
    ax.text(x, y, t, color="white", fontsize=fs, weight="bold", ha="center", va="center", zorder=5)
def ln(p, q, c=GREY, lw=1.6, ls="-", z=2):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=lw, ls=ls, zorder=z)
C = {"PIU": (2.6, 4.3), "CIX": (3.8, 4.3), "TRU": (5.0, 4.3), "LIM": (6.2, 4.3), "AQP": (8.5, 4.3),
     "CAJ": (4.4, 5.75), "TPP": (5.6, 5.75), "HYO": (6.8, 5.75), "CUZ": (8.0, 5.75), "PUN": (9.2, 5.75)}
CE = [("PIU", "CIX"), ("CIX", "TRU"), ("TRU", "LIM"), ("LIM", "AQP"), ("TRU", "CAJ"), ("CIX", "TPP"), ("PIU", "TPP"), ("CAJ", "TPP"),
      ("TPP", "HYO"), ("LIM", "HYO"), ("HYO", "CUZ"), ("AQP", "CUZ"), ("AQP", "PUN"), ("CUZ", "PUN")]
DOUBLE = {("TRU", "LIM"), ("LIM", "HYO"), ("AQP", "CUZ")}
for a_, b_ in CE:
    p, q = C[a_], C[b_]
    if (a_, b_) in DOUBLE:
        dx, dy = q[0] - p[0], q[1] - p[1]; L = (dx * dx + dy * dy) ** .5; ox, oy = -dy / L * .07, dx / L * .07
        ln((p[0] + ox, p[1] + oy), (q[0] + ox, q[1] + oy), NAVY, 2.2); ln((p[0] - ox, p[1] - oy), (q[0] - ox, q[1] - oy), NAVY, 2.2)
    else:
        ln(p, q, NAVY, 2.4)
t = np.linspace(0, np.pi, 40); ax.plot(5.0 + 1.2 * np.cos(t), 4.0 - .45 * np.sin(t), color=PURPLE, lw=1.8, ls=":", zorder=2)
ax.text(4.25, 3.3, "lambda exprés LIM–CIX", fontsize=8, color=PURPLE, ha="center")
for k, p in C.items(): node(*p, k + "-CR", RED if k == "LIM" else NAVY, w=1.0, h=.46, fs=8.5)
cl = (4.4, 1.6)
for dx, dy, r in ((-.5, 0, .45), (0, .18, .55), (.5, 0, .45), (0, -.15, .5)):
    ax.add_patch(Ellipse((cl[0] + dx, cl[1] + dy), 2 * r * 1.4, 2 * r * .8, fc="#E8DDF0", ec="none", zorder=1))
ax.text(*cl, "INTERNET", ha="center", va="center", fontsize=10.5, weight="bold", color=PURPLE, zorder=5)
ln((3.9, 2.0), C["PIU"], PURPLE, 2.4); ln((4.9, 2.0), C["LIM"], PURPLE, 2.4)
ax.text(2.55, 2.8, "Máncora\n(SAm-1)", fontsize=8.5, color=PURPLE, weight="bold", ha="center")
ax.text(5.15, 2.75, "Lurín", fontsize=8.5, color=PURPLE, weight="bold", ha="right")
A = {"LIM-AG": (6.6, 2.7), "ICA-AG": (8.3, 2.7)}
for k, p in A.items(): node(*p, k, BLUE, w=1.1, h=.46, fs=8.5)
for a_, cs in (("LIM-AG", ("LIM", "HYO")), ("ICA-AG", ("LIM", "AQP"))):
    for c in cs: ln(A[a_], C[c], BLUE, 1.8, z=1)
D = (7.45, 1.3); node(*D, "CAN-DS", TEAL, w=1.1, h=.46, fs=8.5)
for a_ in A: ln(D, A[a_], TEAL, 1.8)
ax.add_patch(FancyBboxPatch((7.0, .2), .9, .38, boxstyle="round,pad=.02,rounding_size=.08", fc=GREEN, ec="none", zorder=4))
ax.text(7.45, .39, "Conexión", fontsize=8, color="white", weight="bold", ha="center", va="center", zorder=5); ln((7.45, .58), D, GREEN, 1.6)
for x, y, t, c in ((.05, 5.1, "CORE\nmalla parcial\n6 anillos", NAVY), (.05, 2.9, "AGREGACIÓN\n2 subidas a\n2 core distintos", BLUE),
                   (.05, 1.65, "DISTRIBUCIÓN\n2 subidas a\n2 agregaciones", TEAL), (.05, .5, "INTERNET en 2\nnodos core distintos", PURPLE)):
    ax.text(x, y, t, fontsize=9, weight="bold", color=c, va="center", linespacing=1.3)
ax.text(5.0, 6.35, "Sierra y selva", fontsize=8.5, color=GREY, ha="center"); ax.text(3.2, 3.8, "Costa", fontsize=8.5, color=GREY, ha="center")
planes = [("PLANO DE CONTROL", ["IS-IS L2 (underlay, área 49.0001)", "SR-MPLS + LDP (transición)", "MP-BGP con 2 RR (Lima y Arequipa)",
                                 "BFD 3×10 ms · TI-LFA < 50 ms"], NAVY, 6.0),
          ("PLANO DE DATOS / SERVICIOS", ["L3VPN: INTERNET · REDNACE (Estado)", "EVPN/VPLS/VPWS para operadores", "QoS DiffServ (EF, AF41, AF31, BE)",
                                          "IPv4 + IPv6 doble pila"], BLUE, 3.75),
          ("PLANO DE GESTIÓN", ["iMaster NCE-IP / NCE-T", "VRF GESTION fuera de banda (DCN)", "SNMPv3 · NETCONF · telemetría", "HWTACACS + SSHv2"], TEAL, 1.5)]
for t, items, c, y in planes:
    ax.add_patch(FancyBboxPatch((9.85, y - 1.0), 3.7, 2.0, boxstyle="round,pad=.02,rounding_size=.18", fc="white", ec=c, lw=2.2))
    ax.text(10.05, y + .72, t, color=c, fontsize=10.5, weight="bold")
    for i, it in enumerate(items): ax.text(10.1, y + .3 - i * .36, "•  " + it, fontsize=8.8, color=INK)
pass
save(fig, "fig3_hld.png")

# ---------- Fig 4: LLD ----------
plan = json.load(open(sys.argv[2]))
fig, ax = plt.subplots(figsize=(11, 11.5)); peru(ax, alpha=.35)
P = {h: CITY[r["city"]] for h, r in plan.items()}
P.update({"LUR-IGW01": (-79.4, -12.9), "ISP-UPSTREAM": (-81.0, -8.6), "MAN-IGW01": (-81.3, -3.9), "LIM-AG01": (-77.4, -13.5),
          "ICA-AG01": (-74.6, -15.3), "CAN-DS01": (-77.2, -15.3), "HYO-CR01": (-74.5, -11.2), "PUN-CR01": (-69.6, -15.5), "CIX-CR01": (-80.2, -6.6),
          "CAJ-CR01": (-78.0, -7.6), "HYO-CR01": (-74.8, -11.6), "AQP-CR01": (-71.9, -16.6)})
seen = {}
for h, r in plan.items():
    for i in r["ifs"]:
        pr = i["peer"]
        if pr not in P: continue
        key = tuple(sorted((h, pr))); net = str(__import__("ipaddress").ip_interface(i["ip"]).network)
        if (key, net) in seen: continue
        n = sum(1 for k in seen if k[0] == key); seen[(key, net)] = 1
        (x1, y1), (x2, y2) = P[h], P[pr]
        if n:  # enlace paralelo
            dx, dy = x2 - x1, y2 - y1; L = (dx * dx + dy * dy) ** .5; ox, oy = -dy / L * .25, dx / L * .25
            x1, x2, y1, y2 = x1 + ox, x2 + ox, y1 + oy, y2 + oy
        col = {"int": NAVY, "ebgp": PURPLE}.get(i["kind"], GREY)
        ls = ":" if "expres" in i["desc"] else "-"
        ax.plot([x1, x2], [y1, y2], color=col, lw=1.8, zorder=1, ls=ls)
        f = .5 if not n else .3
        ax.text(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f, net, fontsize=6.4, color="#3D4756", ha="center", va="center", zorder=3,
                bbox=dict(boxstyle="round,pad=.1", fc="white", ec="none", alpha=.85))
for h, (x, y) in P.items():
    if h not in plan: continue
    role = plan[h]["role"]; c = {"core": NAVY, "igw": PURPLE, "agg": BLUE, "dis": TEAL, "isp": GREY}[role]
    ax.add_patch(FancyBboxPatch((x - .6, y - .3), 1.2, .6, boxstyle="round,pad=.02,rounding_size=.12", fc=RED if h == "LIM-CR01" else c, ec="white", lw=1.5, zorder=4))
    ax.text(x, y + .07, h, color="white", fontsize=7.4 if len(h) < 11 else 6.4, weight="bold", ha="center", va="center", zorder=5)
    ax.text(x, y - .16, plan[h]["lo"] + "/32", color="white", fontsize=6.6, ha="center", va="center", zorder=5)
ax.set_xlim(-82.6, -68.5); ax.set_ylim(-18.2, -3.2)
ax.set_title("LLD del laboratorio: loopbacks y subredes /30 (core, PoP, agregación y distribución)", fontsize=12, weight="bold", loc="left")
save(fig, "fig4_lld.png")

# ---------- Fig 5: HA ----------
fig, ax = plt.subplots(figsize=(12, 5.2)); ax.set_xlim(0, 12); ax.set_ylim(0, 5.2); ax.axis("off")
cols = [("Equipo", "MPU 1:1\nSFU 7+1\nFuentes N+1\nVentiladores N+1\nISSU · NSR · GR", NAVY),
        ("Enlace", "Anillos con\n2 rutas físicas\nEnlaces dobles\nLIM–HYO y AQP–CUZ\nOLP 1+1 (DWDM)", BLUE),
        ("Red", "TI-LFA + BFD\n< 50 ms\nDIS → 2 AG → 2 core\n2 Route Reflectors\nBGP PIC", TEAL),
        ("Sitio", "2 salidas a Internet\nLurín + Máncora\nNOC Lima + AQP\nBaterías 8 h\n+ grupo electrógeno", GREEN),
        ("Servicio", "SLA core\n99,999 %\nLatencia\n≈ 25 ms ida y vuelta\nJitter < 0,5 ms", ORANGE)]
for k, (t, s_, c) in enumerate(cols):
    x = .15 + k * 2.38
    ax.add_patch(FancyBboxPatch((x, .3), 2.2, 4.0, boxstyle="round,pad=.02,rounding_size=.2", fc=c, ec="none"))
    ax.text(x + 1.1, 3.75, t.upper(), color="white", fontsize=13, weight="bold", ha="center")
    ax.text(x + 1.1, 1.95, s_, color="white", fontsize=9.5, ha="center", va="center", linespacing=1.7)
ax.text(.15, 4.75, "Alta disponibilidad por capas: si algo falla, siempre hay un plan B", fontsize=14, weight="bold", color=INK)
save(fig, "fig5_ha.png")
print("figuras ok")
