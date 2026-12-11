"""GNS3 de la RNP (Avance 1): core 10 nodos + PoP Lurín (IGW) + 2 nodos de agregación de muestra + ISP.
IS-IS L2 (underlay) + MPLS LDP (core sin BGP) + iBGP con 2 Route Reflectors (LIM y AQP) + eBGP hacia Internet."""
import json, os, sys, uuid, copy, ipaddress as ip, xml.dom.minidom as md
sys.path.insert(0, os.path.dirname(__file__))
from rnp_data import CITY, CORE, CODE, CORE_LINKS, EXPRESS, AGG

TPL, OUT, CMD = sys.argv[1:4]
src = json.load(open(TPL)); T = src["topology"]
rtpl = next(n for n in T["nodes"] if n["node_type"] == "dynamips")
ptpl = next(n for n in T["nodes"] if n["node_type"] == "vpcs")
ltpl = T["links"][0]
NAME = os.path.basename(OUT); os.system(f'rm -rf "{OUT}"'); os.makedirs(OUT)
ASN, ISP_ASN = 64500, 65010

def pos(city, dx=0, dy=0):
    lon, lat = CITY[city]; return int((lon + 75) * 95) + dx, int(-(lat + 11) * 95) + dy

R = {}   # hostname -> dict
def add(h, city, lo, dx=0, dy=0, role="core"):
    R[h] = {"city": city, "lo": lo, "pos": pos(city, dx, dy), "ifs": [], "role": role}
for i, c in enumerate(CORE, 1):
    add(f"{CODE[c]}-CR01", c, f"10.255.0.{i}")
add("LUR-IGW01", "Lurín", "10.255.0.20", -210, 0, "igw")
add("MAN-IGW01", "Máncora", "10.255.0.21", 0, -20, "igw")
add("ISP-UPSTREAM", "Lurín", "8.8.8.8", -420, -250, "isp")
add("LIM-AG01", "Lima", "10.255.1.14", -150, -60, "agg")
add("ICA-AG01", "Ica", "10.255.1.10", 0, 0, "agg")
add("CAN-DS01", "Cañete", "10.255.16.130", -60, 0, "dis")
PORTS = ["f0/0", "f0/1"] + [f"f{s}/{p}" for s in range(1, 7) for p in (0, 1)]

def nxt(h):
    used = {i["if"] for i in R[h]["ifs"]}; return next(p for p in PORTS if p not in used)

LINKS = []
core_net = ip.ip_network("10.0.0.0/24").subnets(new_prefix=30)
agg_net = ip.ip_network("10.0.4.0/22").subnets(new_prefix=30)
dis_net = ip.ip_network("10.0.8.0/21").subnets(new_prefix=30)
def link(a, b, net, metric, desc, kind="int"):
    hs = list(net.hosts()); ia, ib = nxt(a), nxt(b)
    R[a]["ifs"].append({"if": ia, "ip": f"{hs[0]}/30", "peer": b, "metric": metric, "kind": kind, "desc": desc})
    R[b]["ifs"].append({"if": ib, "ip": f"{hs[1]}/30", "peer": a, "metric": metric, "kind": kind, "desc": desc})
    LINKS.append((a, ia, b, ib))
def asc(t): return t.translate(str.maketrans("áéíóúñÁÉÍÓÚÑ–", "aeiounAEIOUN-"))
for a, b, km, ruta, tag in CORE_LINKS:
    link(f"{CODE[a]}-CR01", f"{CODE[b]}-CR01", next(core_net), max(10, km // 10), asc(f"Core {a}-{b}{(' ' + tag) if tag else ''} 100G {km}km {ruta}")[:80])
for a, b, km, ruta in EXPRESS:
    link(f"{CODE[a]}-CR01", f"{CODE[b]}-CR01", next(core_net), max(10, km // 10), asc(f"Lambda expres {a}-{b} 100G (bypass optico en Trujillo)"))
link("LIM-CR01", "LUR-IGW01", next(core_net), 10, "Lima-PoP Lurin 100G")
link("PIU-CR01", "MAN-IGW01", next(core_net), 20, "Piura-PoP Mancora 100G (cable SAm-1)")
AGI = {c: i for i, (c, *_r) in enumerate(AGG, 1)}          # índice = N.° del Cuadro N.° 2 del Anexo
def agnet(city, k): return ip.ip_network(f"{ip.ip_address('10.0.4.0') + (AGI[city] - 1) * 8 + 4 * k}/30")
def dsnet(n, k): return ip.ip_network(f"{ip.ip_address('10.0.8.0') + (n - 1) * 8 + 4 * k}/30")
CAN_N = 130  # San Vicente de Cañete = N.° 130 del Cuadro N.° 3 del Anexo
link("LIM-AG01", "LIM-CR01", agnet("Lima", 0), 20, "Uplink 1 10G Agregacion Lima-Core Lima")
link("LIM-AG01", "HYO-CR01", agnet("Lima", 1), 40, "Uplink 2 10G Agregacion Lima-Core Huancayo (Carretera Central)")
link("ICA-AG01", "LIM-CR01", agnet("Ica", 0), 40, "Uplink 1 10G Agregacion Ica-Core Lima (Panamericana Norte)")
link("ICA-AG01", "AQP-CR01", agnet("Ica", 1), 80, "Uplink 2 10G Agregacion Ica-Core Arequipa (Panamericana Sur)")
link("CAN-DS01", "LIM-AG01", dsnet(CAN_N, 0), 20, "Uplink 1 10G Distribucion Canete-Agregacion Lima")
link("CAN-DS01", "ICA-AG01", dsnet(CAN_N, 1), 20, "Uplink 2 10G Distribucion Canete-Agregacion Ica")
# eBGP hacia Internet: dos salidas en dos nodos core distintos (pizarra: nube conectada a C3 y C6)
for k, h in enumerate(["LUR-IGW01", "MAN-IGW01"]):
    hs = list(ip.ip_network(f"203.0.113.{4 * k}/30").hosts()); ia, ib = nxt(h), nxt("ISP-UPSTREAM")
    R[h]["ifs"].append({"if": ia, "ip": f"{hs[0]}/30", "peer": "ISP-UPSTREAM", "kind": "ebgp", "desc": "eBGP Upstream internacional AS65010"})
    R["ISP-UPSTREAM"]["ifs"].append({"if": ib, "ip": f"{hs[1]}/30", "peer": h, "kind": "ebgp", "desc": f"eBGP RNP AS64500 via {h}"})
    LINKS.append((h, ia, "ISP-UPSTREAM", ib))
LANS = {"CAN-DS01": ("198.51.100.0/25", "PC-CANETE", (0, 110))}
for h, (net, pc, d) in LANS.items():
    n = ip.ip_network(net); i = nxt(h)
    R[h]["ifs"].append({"if": i, "ip": f"{n.network_address + 1}/25", "peer": pc, "kind": "lan", "desc": f"LAN usuarios {pc}"})
    LINKS.append((pc, "e0", h, i))

def full(p): return "FastEthernet" + p[1:]
def mask(a): return str(ip.ip_interface(a).netmask)
def sysid(lo):
    o = [int(x) for x in lo.split(".")]; s = "".join(f"{x:03d}" for x in o)
    return f"{s[0:4]}.{s[4:8]}.{s[8:12]}"

RRS = ["LIM-CR01", "AQP-CR01"]
CLIENTS = ["LUR-IGW01", "MAN-IGW01", "CAN-DS01"]
IGW = {"LUR-IGW01": ("203.0.113.2", 200, 0), "MAN-IGW01": ("203.0.113.6", 100, 2)}

def cfg(h):
    r = R[h]; L = []
    if r["role"] != "isp":
        L += ["mpls label protocol ldp", "!", "interface Loopback0", f" description Router-ID / LDP / BGP {h}",
              f" ip address {r['lo']} 255.255.255.255", " ip router isis RNP", "!"]
    else:
        L += ["interface Loopback0", " description Simula Internet (destino de prueba)", f" ip address {r['lo']} 255.255.255.255", "!"]
    for i in r["ifs"]:
        L += [f"interface {full(i['if'])}", f" description {i['desc']}", f" ip address {ip.ip_interface(i['ip']).ip} {mask(i['ip'])}"]
        if i["kind"] == "int":
            L += [" ip router isis RNP", " isis network point-to-point", f" isis metric {i['metric']} level-2", " mpls ip"]
        L += [" duplex auto", " speed auto", " no shutdown", "!"]
    if r["role"] != "isp":
        L += ["router isis RNP", f" net 49.0001.{sysid(r['lo'])}.00", " is-type level-2-only", " metric-style wide",
              " log-adjacency-changes", " passive-interface Loopback0"]
        L += [f" passive-interface {full(i['if'])}" for i in r["ifs"] if i["kind"] == "lan"]
        L += ["!", "mpls ldp router-id Loopback0 force", "!"]
    # BGP
    if h in RRS:
        L += [f"router bgp {ASN}", f" bgp router-id {r['lo']}", " bgp cluster-id 10.255.255.1", " no bgp default ipv4-unicast"]
        peers = [R[c]["lo"] for c in CLIENTS] + [R[x]["lo"] for x in RRS if x != h]
        for p in peers: L += [f" neighbor {p} remote-as {ASN}", f" neighbor {p} update-source Loopback0"]
        L += [" address-family ipv4"]
        for c in CLIENTS: L += [f"  neighbor {R[c]['lo']} activate", f"  neighbor {R[c]['lo']} route-reflector-client"]
        for x in RRS:
            if x != h: L.append(f"  neighbor {R[x]['lo']} activate")
        L += [" exit-address-family", "!"]
    elif h in CLIENTS:
        L += [f"router bgp {ASN}", f" bgp router-id {r['lo']}", " no bgp default ipv4-unicast"]
        for x in RRS: L += [f" neighbor {R[x]['lo']} remote-as {ASN}", f" neighbor {R[x]['lo']} update-source Loopback0"]
        if h in IGW: L += [f" neighbor {IGW[h][0]} remote-as {ISP_ASN}", " neighbor " + IGW[h][0] + " description Upstream-internacional"]
        L += [" address-family ipv4"]
        for x in RRS:
            L.append(f"  neighbor {R[x]['lo']} activate")
            if h in IGW: L.append(f"  neighbor {R[x]['lo']} next-hop-self")
        if h in IGW:
            p, lp, pre = IGW[h]
            L += [f"  neighbor {p} activate", f"  neighbor {p} prefix-list PL-RNP-OUT out",
                  f"  neighbor {p} route-map RM-ISP-IN in", f"  neighbor {p} route-map RM-ISP-OUT out",
                  "  aggregate-address 198.51.100.0 255.255.255.0 summary-only"]
        if h in LANS:
            n = ip.ip_network(LANS[h][0]); L.append(f"  network {n.network_address} mask {n.netmask}")
        L += [" exit-address-family", "!"]
        if h in IGW:
            p, lp, pre = IGW[h]
            L += ["ip prefix-list PL-RNP-OUT seq 10 permit 198.51.100.0/24", "!",
                  "route-map RM-ISP-IN permit 10", f" set local-preference {lp}", "!",
                  "route-map RM-ISP-OUT permit 10"] + ([f" set as-path prepend {ASN} {ASN}"] if pre else []) + ["!"]
    elif r["role"] == "isp":
        L += [f"router bgp {ISP_ASN}", " bgp router-id 8.8.8.8", f" neighbor 203.0.113.1 remote-as {ASN}", f" neighbor 203.0.113.5 remote-as {ASN}",
              " network 8.8.8.8 mask 255.255.255.255", "!"]
    # dedupe repeated activate lines
    out = []
    for l in L:
        if out and l == out[-1] and "activate" in l: continue
        out.append(l)
    return out

nodes, ids, cmds = [], {}, []
for k, (h, r) in enumerate(R.items(), 1):
    n = copy.deepcopy(rtpl); nid = str(uuid.uuid4()); ids[h] = nid
    n.update(name=h, node_id=nid, console=5000 + k, x=r["pos"][0], y=r["pos"][1]); n["label"]["text"] = h
    used_slots = {int(i["if"][1]) for i in r["ifs"]}
    props = {"dynamips_id": k, "mac_addr": f"ca{k:02d}.5e00.0000", "slot0": "C7200-IO-2FE"}
    for s in range(1, 7): props[f"slot{s}"] = "PA-2FE-TX" if s in used_slots else None
    n["properties"].update(props); nodes.append(n)
    body = cfg(h)
    head = ["!", "hostname " + h, "!", "ip cef", "no ip domain-lookup", "no ip icmp rate-limit unreachable", "ip tcp synwait 5", "no cdp log mismatch duplex", "!"]
    tail = ["line con 0", " exec-timeout 0 0", " logging synchronous", " privilege level 15", " no login",
            "line aux 0", " exec-timeout 0 0", " logging synchronous", " privilege level 15", " no login", "!", "end", ""]
    dd = os.path.join(OUT, "project-files", "dynamips", nid, "configs"); os.makedirs(dd)
    open(os.path.join(dd, f"i{k}_startup-config.cfg"), "w").write("\n".join(head + body + tail))
    cmds.append(f"! ===== {h} ({r['city']}) =====\nconfigure terminal\nhostname {h}\n" + "\n".join(l for l in body if l != "!") + "\nend\nwrite memory\n")

pcl = []
for k, (h, (net, pc, d)) in enumerate(LANS.items(), 1):
    n = copy.deepcopy(ptpl); nid = str(uuid.uuid4()); ids[pc] = nid
    x, y = R[h]["pos"]; n.update(name=pc, node_id=nid, console=5040 + k, x=x + d[0], y=y + d[1]); n["label"]["text"] = pc; nodes.append(n)
    nn = ip.ip_network(net); line = f"ip {nn.network_address + 10} {nn.network_address + 1} 25"
    dd = os.path.join(OUT, "project-files", "vpcs", nid); os.makedirs(dd)
    open(os.path.join(dd, "startup.vpc"), "w").write(f"set pcname {pc}\n{line}\n"); pcl.append(f"{pc}: {line}")

def ap(p):
    if p == "e0": return 0, 0
    a, b = p[1:].split("/"); return int(a), int(b)
links = []
for a, ia, b, ib in LINKS:
    l = copy.deepcopy(ltpl); l["link_id"] = str(uuid.uuid4())
    for k, (nm, p) in enumerate([(a, ia), (b, ib)]):
        ad, pt = ap(p); e = l["nodes"][k]; e.update(node_id=ids[nm], adapter_number=ad, port_number=pt); e["label"]["text"] = p
    links.append(l)

def text(t, x, y, color, size=11):
    return {"drawing_id": str(uuid.uuid4()), "locked": False, "rotation": 0, "x": x, "y": y, "z": 2,
            "svg": f'<svg width="{int(size * 0.72 * len(t)) + 12}" height="{size * 2}"><text font-family="TypeWriter" font-size="{size}.0" font-weight="bold" fill="{color}" fill-opacity="1.0">{t}</text></svg>'}
draw = [text("RED NACIONAL DEL PERU (RNP) - Avance 1 v2 (observaciones del docente)", -60, -780, "#000000", 15),
        text("Underlay: IS-IS L2 area 49.0001 + MPLS LDP (core sin BGP) | 10 nodos core, 6 anillos, lambda expres LIM-CIX", -60, -750, "#1f5fd0"),
        text("Overlay: iBGP AS64500, RR en LIM-CR01 y AQP-CR01 | Internet por 2 nodos core: Lurin (principal) y Mancora (respaldo)", -60, -730, "#1f5fd0"),
        text("Jerarquia con doble conexion: CAN-DS01 -> LIM-AG01 + ICA-AG01 -> LIM/HYO + LIM/AQP", -60, -710, "#008000"),
        text("ACLARACION: routers Cisco 7200 SOLO para la practica. Equipos reales del diseno: Huawei NetEngine 8000", -60, -690, "#d07000")]
for d in draw: md.parseString(d["svg"])
proj = {k: v for k, v in src.items() if k != "topology"}
proj.update(name=NAME, project_id=str(uuid.uuid4()), revision=9, auto_start=False, zoom=60)
proj["topology"] = {"computes": [], "drawings": draw, "links": links, "nodes": nodes}
json.dump(proj, open(os.path.join(OUT, NAME + ".gns3"), "w"), indent=4)
open(CMD, "w").write("\n".join(cmds) + "\n! ===== PCs (VPCS) =====\n" + "\n".join(pcl) + "\nsave\n")
json.dump({h: {k: v for k, v in r.items()} for h, r in R.items()}, open(os.path.join(os.path.dirname(CMD), "rnp_lab_plan.json"), "w"), indent=1, ensure_ascii=False)
print("ok", len(nodes), "nodos", len(links), "enlaces")
