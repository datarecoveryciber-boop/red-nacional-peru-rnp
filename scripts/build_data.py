"""Arma data.json del sitio a partir de los mismos datos del diseño (rnp_data.py), el Anexo N.° 1 y el lab GNS3."""
import json, math, sys, unicodedata, ipaddress as ip
sys.path.insert(0, "/home/claude/rnp")
from rnp_data import *

OUT = sys.argv[1]
S, LON0, LAT0, KX = 55.0, -81.6, -0.2, math.cos(math.radians(10))
def pj(lon, lat): return [round((lon - LON0) * S * KX, 1), round((LAT0 - lat) * S, 1)]

# ---- departamentos (SVG) ----
geo = json.load(open("/home/claude/ext/pgeo/peru_departamental_simple.geojson"))
deps = []
for f in geo["features"]:
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    dstr = []
    for poly in polys:
        for ring in poly:
            pts, last = [], None
            for lon, lat in ring:
                p = pj(lon, lat)
                if last and abs(p[0] - last[0]) + abs(p[1] - last[1]) < .8: continue
                pts.append(p); last = p
            if len(pts) > 2: dstr.append("M" + "L".join(f"{x},{y}" for x, y in pts) + "Z")
    deps.append({"name": f["properties"]["NOMBDEP"], "code": f["properties"]["FIRST_IDDP"], "d": "".join(dstr)})

PL = {**CITY, **WAY}
places = {k: pj(*v) for k, v in PL.items()}

# ---- core ----
core = []
for i, c in enumerate(CORE, 1):
    core.append({"id": c, "code": CODE[c], "host": f"{CODE[c]}-CR01", "lo": f"10.255.0.{i}", "hops": HOPS[c], "via": VIA.get(c, ""), "why": WHY[c],
                 "mand": c in ("Lima", "Cajamarca", "Huancayo", "Puno")})
# ---- enlaces (mismo orden que el laboratorio GNS3) ----
links = []
nets = ip.ip_network("10.0.0.0/24").subnets(new_prefix=30)
for (a, b, km, ruta, tag), r in zip(CORE_LINKS, ROUTE):
    links.append({"id": f"{CODE[a]}-{CODE[b]}{('-' + tag) if tag else ''}", "a": a, "b": b, "tag": tag, "km": km, "ruta": ruta, "route": r,
                  "kind": "core", "net": str(next(nets)), "metric": max(10, km // 10)})
for (a, b, km, ruta), r in zip(EXPRESS, EXPRESS_ROUTE):
    links.append({"id": f"{CODE[a]}-{CODE[b]}-x", "a": a, "b": b, "tag": "exprés", "km": km, "ruta": ruta, "route": r, "kind": "express",
                  "net": str(next(nets)), "metric": max(10, km // 10)})
igw = [{"id": "LUR", "host": "LUR-IGW01", "site": "Lurín", "core": "Lima", "cost": 1, "lo": "10.255.0.20", "net": str(next(nets)), "ebgp": "203.0.113.0/30",
        "rol": "Salida principal: llegan los cables submarinos internacionales"},
       {"id": "MAN", "host": "MAN-IGW01", "site": "Máncora", "core": "Piura", "cost": 10, "lo": "10.255.0.21", "net": str(next(nets)), "ebgp": "203.0.113.4/30",
        "rol": "Salida de respaldo: estación del cable SAm-1"}]
RING_LINKS = [[0, 1], [2, 5, 6, 3], [4, 7, 5], [0, 3, 6, 8, 9], [9, 11, 13, 12], [14, 16, 15]]
rings = [{"name": n, "nodes": ns, "role": RING_ROLE[n], "links": [links[i]["id"] for i in RING_LINKS[k]]} for k, (n, ns) in enumerate(RINGS)]

# ---- agregación (orden = Cuadro N.° 2 del Anexo) ----
CU2 = ["AMAZONAS", "ANCASH", "APURIMAC", "AREQUIPA", "AYACUCHO", "CAJAMARCA", "CUSCO", "HUANCAVELICA", "HUANUCO", "ICA", "JUNIN", "LA LIBERTAD",
       "LAMBAYEQUE", "LIMA", "MADRE DE DIOS", "MOQUEGUA", "PASCO", "PIURA", "PUNO", "SAN MARTIN", "TACNA", "UCAYALI"]
INEI = {"AMAZONAS": "01", "ANCASH": "02", "APURIMAC": "03", "AREQUIPA": "04", "AYACUCHO": "05", "CAJAMARCA": "06", "CALLAO": "07", "CUSCO": "08",
        "HUANCAVELICA": "09", "HUANUCO": "10", "ICA": "11", "JUNIN": "12", "LA LIBERTAD": "13", "LAMBAYEQUE": "14", "LIMA": "15", "LORETO": "16",
        "MADRE DE DIOS": "17", "MOQUEGUA": "18", "PASCO": "19", "PIURA": "20", "PUNO": "21", "SAN MARTIN": "22", "TACNA": "23", "TUMBES": "24", "UCAYALI": "25"}
agg = []
for n, ((c, a, b, div, det), dep) in enumerate(zip(AGG, CU2), 1):
    base = ip.ip_address("10.0.4.0") + (n - 1) * 8
    def rt(core_):
        if c == core_: return [c]  # coubicado: enlace local dentro del mismo edificio
        return AGG_ROUTE.get((c, core_), [c, core_])
    agg.append({"n": n, "city": c, "dep": dep, "inei": INEI[dep], "coreA": a, "coreB": b, "div": div, "det": det,
                "host1": f"{c[:3].upper()}-AG01", "host2": f"{c[:3].upper()}-AG02", "lo1": f"10.255.1.{n}", "lo2": f"10.255.2.{n}",
                "up1": f"{base}/30", "up2": f"{base + 4}/30", "routeA": rt(a), "routeB": rt(b)})
AGCITY = {a["dep"]: a["city"] for a in agg}
AGCITY["CALLAO"] = "Lima"

# ---- distribución (Cuadro N.° 3 del Anexo, 180 capitales) ----
dist = json.load(open("/home/claude/dist180.json"))
caps = json.load(open("/home/claude/ext/pgeo/peru_capital_provincia.geojson"))["features"]
def norm(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper().replace(" ", "").replace(".", "")
cidx = {(norm(f["properties"]["DEPARTAM"]), norm(f["properties"]["PROVINCIA"])): f["geometry"]["coordinates"] for f in caps}
cidx[("ANCASH", "CARLOSFERMINFITZCARRALD")] = cidx[("ANCASH", "CARLOSFFITZCARRALD")]
cidx[("MOQUEGUA", "GENERALSANCHEZCERRO")] = cidx[("MOQUEGUA", "GRALSANCHEZCERRO")]
def gd(p, q): return math.hypot((p[0] - q[0]) * KX, p[1] - q[1])
dout = []
for r in dist:
    lon, lat = cidx[(norm(r["dep"]), norm(r["prov"]))]
    ag1 = AGCITY.get(r["dep"])
    others = sorted((a["city"] for a in agg), key=lambda c: gd((lon, lat), CITY[c]))
    if ag1 is None: ag1 = others[0]                       # Loreto (Yurimaguas): capital regional limítrofe más cercana
    ag2 = next(c for c in others if c != ag1)             # 2.ª subida: otra capital regional (Anexo 1.4.3)
    n = r["n"]; base = ip.ip_address("10.0.8.0") + (n - 1) * 8
    code = INEI.get(r["dep"], "00")
    dout.append({"n": n, "inei": r["code"], "dep": r["dep"].title(), "prov": r["prov"].title(), "cap": r["cap"].title().replace("Decañete", "De Cañete"),
                 "xy": pj(lon, lat), "ag1": ag1, "ag2": ag2, "lo": f"10.255.16.{n}" if n < 256 else "", "up1": f"{base}/30", "up2": f"{base + 4}/30",
                 "v6": f"2001:db8:{int(code)}::/48", "mgmt": f"172.16.{int(code)}.0/24"})
deptab = [{"dep": k.title(), "inei": v, "agg": AGCITY.get(k, "—"), "mgmt": f"172.16.{int(v)}.0/24", "v6": f"2001:db8:{int(v)}::/48",
           "ndist": sum(1 for x in dout if x["dep"].upper() == k)} for k, v in sorted(INEI.items(), key=lambda kv: kv[1])]

lab = json.load(open("/home/claude/rnp/out/rnp_lab_plan.json"))
labnodes = [{"host": h, "city": r["city"], "role": r["role"], "lo": r["lo"],
             "ifs": [{"if": i["if"], "ip": i["ip"], "peer": i["peer"], "desc": i["desc"]} for i in r["ifs"]]} for h, r in lab.items()]

data = {"proj": {"S": S, "LON0": LON0, "LAT0": LAT0, "KX": KX, "w": 770, "h": 1030}, "deps": deps, "places": places,
        "core": core, "links": links, "igw": igw, "rings": rings, "agg": agg, "dist": dout, "deptab": deptab, "lab": labnodes}
json.dump(data, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(deps), len(core), len(links), len(agg), len(dout), "bytes", len(json.dumps(data)))
from collections import Counter
print(Counter((x["ag1"], x["ag2"]) for x in dout).most_common(5))
print([x for x in dout if x["n"] in (66, 130, 137)])
