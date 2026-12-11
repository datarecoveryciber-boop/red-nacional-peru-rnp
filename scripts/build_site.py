"""Arma la carpeta del repositorio: index.html autocontenido + assets + descargas + data + README."""
import json, os, shutil, csv, subprocess, sys
OUT = sys.argv[1]
B, R = "/home/claude/site_build", "/home/claude/rnp"
shutil.rmtree(OUT, ignore_errors=True)
for d in ("assets/img", "descargas", "data", "scripts"): os.makedirs(os.path.join(OUT, d))
subprocess.run(["python3", f"{B}/build_data.py", f"{OUT}/data/rnp.json"], check=True)
data = open(f"{OUT}/data/rnp.json").read()
html = open(f"{B}/template.html").read().replace("__DATA__", data.replace("</", "<\\/"))
open(f"{OUT}/index.html", "w").write(html)
open(f"{OUT}/.nojekyll", "w").write("")
for src, dst in [("figs/fig1_topologia_fisica.png", "topologia_fisica.png"), ("figs/fig6_pizarra.png", "topologia_pizarra.png"),
                 ("figs/fig2_anillos.png", "anillos.png"), ("figs/fig3_hld.png", "hld.png"), ("figs/fig4_lld.png", "lld.png"), ("figs/fig5_ha.png", "alta_disponibilidad.png")]:
    shutil.copy(f"{R}/{src}", f"{OUT}/assets/img/{dst}")
# descargas
shutil.copy(f"{R}/Informe_RNP_Avance1.docx", f"{OUT}/descargas/")
shutil.copy(f"{R}/RNP_Avance1.pptx", f"{OUT}/descargas/")
shutil.copy(f"{R}/out/comandos_RNP.txt", f"{OUT}/descargas/comandos_RNP_Avance1.txt")
os.chdir(f"{R}/out")
subprocess.run("rm -rf port && mkdir port && cp -r RNP_Avance1/project-files port/ && cp RNP_Avance1/RNP_Avance1.gns3 port/project.gns3 && "
               f"(cd port && zip -qr {OUT}/descargas/RNP_Avance1.gns3project project.gns3 project-files) && zip -qr {OUT}/descargas/RNP_Avance1_GNS3.zip RNP_Avance1",
               shell=True, check=True)
# datos abiertos en CSV
D = json.loads(data)
def wcsv(name, head, rows):
    with open(f"{OUT}/data/{name}", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(head); w.writerows(rows)
wcsv("nodos_core.csv", ["nodo", "hostname", "loopback", "saltos_a_lima", "justificacion"], [[c["id"], c["host"], c["lo"], c["hops"], c["why"]] for c in D["core"]])
wcsv("enlaces_core.csv", ["enlace", "tipo", "km", "subred", "metrica_isis", "ruta_fisica"],
     [[l["id"], l["kind"], l["km"], l["net"], l["metric"], " > ".join(l["route"])] for l in D["links"]])
wcsv("agregacion.csv", ["n", "capital", "departamento", "core_1", "core_2", "rutas_diversas", "loopback_1", "loopback_2", "subida_1", "subida_2", "detalle"],
     [[a["n"], a["city"], a["dep"], a["coreA"], a["coreB"], "si" if a["div"] else "no", a["lo1"], a["lo2"], a["up1"], a["up2"], a["det"]] for a in D["agg"]])
wcsv("distribucion.csv", ["n", "codigo_inei", "departamento", "provincia", "capital", "agregacion_1", "agregacion_2", "loopback", "subida_1", "subida_2", "gestion", "ipv6"],
     [[d["n"], d["inei"], d["dep"], d["prov"], d["cap"], d["ag1"], d["ag2"], d["lo"], d["up1"], d["up2"], d["mgmt"], d["v6"]] for d in D["dist"]])
# scripts generadores (transparencia)
for f in ("rnp_data.py", "rnp_gns3.py", "rnp_figs.py", "rnp_pizarra.py"): shutil.copy(f"{R}/{f}", f"{OUT}/scripts/")
for f in ("build_data.py", "build_site.py", "template.html"): shutil.copy(f"{B}/{f}", f"{OUT}/scripts/")
shutil.copy(f"{B}/README.md", f"{OUT}/README.md")
print("sitio ok:", sum(len(fs) for _, _, fs in os.walk(OUT)), "archivos;", round(os.path.getsize(f"{OUT}/index.html") / 1024), "KB index.html")
