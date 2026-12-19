"""Idiomas de la web que solo tienen las páginas de Vexo (completo: false en _data/idiomas_web.yml).

    python _herramientas/idiomas_web.py fuente      deja en TRADUCCIONES/_en_traducir.json los textos
                                                    en inglés que hay que traducir (uno por clave)
    python _herramientas/idiomas_web.py generar     comprueba TRADUCCIONES/<código>.json (objeto por clave, o lista
                                                    en el orden de _en_traducir.json) y genera, por idioma:
                                                    _data/i18n/<código>.yml y las 4 páginas de /<código>/vexo/

TRADUCCIONES = ../idiomas_store/web (fuera del repositorio, como las del programa), o --dir.
Los textos salen del inglés: _data/i18n/en.yml (sitio, vexo, novedades, extension), ayuda_vexo.yml,
demo_vexo.yml, extension_popup.yml y el título y la descripción de las páginas de /en/vexo/.
Lo que no se traduce (números, iconos, ✓/✕, nombres de navegadores…) se copia del inglés.
Los .yml generados llevan un aviso: se cambian aquí, no a mano.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

WEB = Path(__file__).resolve().parent.parent
TRADUCCIONES = WEB.parent / "idiomas_store" / "web"

# Claves que no se traducen (expresiones regulares sobre la clave aplanada)
NO_TRADUCIR = [
    r"sitio\.hub\..*", r"sitio\.vexo_nav\.resumen", r"sitio\.vexo_extra\.ext_titulo",
    r".*\.number", r".*\.icon", r"vexo\.comparison\.headers\.1",
    r"vexo\.hero\.video_window_title", r"novedades\.locale",
    r"extension\.hero\.(breadcrumb_current|preview_window_title|preview_site)",
    r"extension\.compat\.browsers\..*", r"help_faq\.categories\.\d+\.id",
    r"demo\.plantillas\.\d+\.tipo", r"popup\.eyebrow",
]
SIMBOLOS = {"✓", "✕", ""}
# Lo que debe quedar igual en la traducción si está en el inglés
LITERALES = ["%s", "«Firma: …»", "<code>firma</code>", "«firma»", "<code>_Firmas</code>", "<code>Plantillas</code>",
             "<code>/</code>", "<kbd>/</kbd>", "<kbd>↑</kbd><kbd>↓</kbd>", "Ctrl+C", "OneDrive", "Dropbox", "Google Drive"]
PAGINAS = {  # carpeta bajo /<código>/vexo/ → (subseccion, include, clave del título y la descripción, página inglesa)
    "": ("inicio", "pages/vexo-body.html", "paginas.vexo", "en/vexo/index.html"),
    "ayuda/": ("ayuda", "pages/help-faq-body.html", "help_faq.seo", None),
    "extension/": ("extension", "pages/extension-body.html", "paginas.extension", "en/vexo/extension/index.html"),
    "changelog/": ("novedades", "pages/changelog-body.html", "paginas.changelog", "en/vexo/changelog/index.html"),
}


def aplanar(x, p, out):
    if isinstance(x, dict):
        for k, v in x.items():
            aplanar(v, f"{p}.{k}" if p else str(k), out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            aplanar(v, f"{p}.{i}", out)
    else:
        out[p] = x


def desaplanar(plano):
    raiz = {}
    for clave, valor in plano.items():
        partes = clave.split(".")
        nodo = raiz
        for parte, siguiente in zip(partes, partes[1:]):
            nodo = nodo.setdefault(parte, {})
        nodo[partes[-1]] = valor

    def listas(n):
        if isinstance(n, dict):
            n = {k: listas(v) for k, v in n.items()}
            if n and all(k.isdigit() for k in n):
                return [n[str(i)] for i in range(len(n))]
        return n
    return listas(raiz)


def portada(ruta):
    t = (WEB / ruta).read_text(encoding="utf-8")
    return yaml.safe_load(t.split("---")[1])


def ingles():
    """Todos los textos en inglés, aplanados."""
    out = {}
    en = yaml.safe_load((WEB / "_data/i18n/en.yml").read_text(encoding="utf-8"))
    for s in ["sitio", "vexo", "novedades", "extension"]:
        aplanar(en[s], s, out)
    aplanar(yaml.safe_load((WEB / "_data/ayuda_vexo.yml").read_text(encoding="utf-8"))["en"], "help_faq", out)
    aplanar(yaml.safe_load((WEB / "_data/demo_vexo.yml").read_text(encoding="utf-8"))["en"], "demo", out)
    aplanar(yaml.safe_load((WEB / "_data/extension_popup.yml").read_text(encoding="utf-8"))["textos"]["en"], "popup", out)
    for _, (_, _, clave, pagina) in PAGINAS.items():
        if pagina:
            fm = portada(pagina)
            out[f"{clave}.title"] = fm["title"]
            out[f"{clave}.description"] = fm["description"]
    return out


def traducibles(en):
    return {k: v for k, v in en.items()
            if not any(re.fullmatch(r, k) for r in NO_TRADUCIR) and not (isinstance(v, str) and v in SIMBOLOS)}


def etiquetas(t):
    return Counter(re.findall(r"</?([a-z]+)", t))


def comprobar(codigo, tr, aTraducir):
    fallos = []
    falta = sorted(set(aTraducir) - set(tr))
    sobra = sorted(set(tr) - set(aTraducir))
    if falta:
        fallos.append(f"faltan {len(falta)}: {falta[:5]}")
    if sobra:
        fallos.append(f"sobran {len(sobra)}: {sobra[:5]}")
    for k, en in aTraducir.items():
        t = tr.get(k)
        if not isinstance(t, str):
            continue
        if not t.strip():
            fallos.append(f"{k}: vacío")
        if etiquetas(t) != etiquetas(en):
            fallos.append(f"{k}: etiquetas HTML distintas")
        for lit in LITERALES:
            if lit in en and lit not in t:
                fallos.append(f"{k}: falta «{lit}»")
    auto, nombre = tr.get("demo.demo_auto", ""), tr.get("demo.plantillas.2.nombre", "")
    if not (auto.startswith("/") and len(auto) > 2 and auto[1:].lower() in nombre.lower()):
        fallos.append(f"demo.demo_auto «{auto}» debe ser / y parte de «{nombre}» (la demo lo escribe sola)")
    return fallos


def generar(directorio):
    idiomas = yaml.safe_load((WEB / "_data/idiomas_web.yml").read_text(encoding="utf-8"))
    en = ingles()
    aTraducir = traducibles(en)
    hechos, errores = [], 0
    for idioma in idiomas:
        c = idioma["c"]
        if idioma["completo"]:
            continue
        archivo = directorio / f"{c}.json"
        if not archivo.exists():
            print(f"  {c}: sin traducción (se omite)")
            continue
        tr = json.loads(archivo.read_text(encoding="utf-8"))
        if isinstance(tr, list):  # lista en el orden de _en_traducir.json (más corta de escribir)
            if len(tr) != len(aTraducir):
                errores += 1
                print(f"  {c}: {len(tr)} textos y hacen falta {len(aTraducir)}")
                continue
            tr = dict(zip(aTraducir, tr))
        fallos = comprobar(c, tr, aTraducir)
        if fallos:
            errores += 1
            print(f"  {c}: {len(fallos)} fallos")
            for f in fallos[:15]:
                print("     ", f)
            continue
        plano = dict(en)
        plano.update({k: v for k, v in tr.items() if k in aTraducir})
        plano["novedades.locale"] = idioma["l"].replace("_", "-")
        datos = desaplanar(plano)
        paginas = datos.pop("paginas")
        cabecera = (f"# {idioma['e']} ({c}): GENERADO por _herramientas/idiomas_web.py desde "
                    f"idiomas_store/web/{c}.json. No editar a mano.\n")
        (WEB / "_data/i18n" / f"{c}.yml").write_text(
            cabecera + yaml.safe_dump(datos, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8", newline="\n")
        for sub, (subseccion, include, clave, _) in PAGINAS.items():
            fm = paginas[clave.split(".")[1]] if clave.startswith("paginas.") else datos["help_faq"]["seo"]
            url = f"https://flowmaticc.github.io/{c}/vexo/{sub}"
            cab = {"layout": "default", "lang": c, "design": "v2", "seccion": "vexo", "subseccion": subseccion,
                   "title": fm["title"], "description": fm["description"], "canonical": url}
            if subseccion == "inicio":
                cab["og_image"] = "/img/vexo/og-vexo.png"
            destino = WEB / c / "vexo" / sub / "index.html"
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text("---\n" + yaml.safe_dump(cab, allow_unicode=True, sort_keys=False, width=1000)
                               + "---\n{% include " + include + " %}\n", encoding="utf-8", newline="\n")
        hechos.append(c)
    # La herramienta Vexo existe en todos los idiomas con traducción
    todos = [i["c"] for i in idiomas if i["completo"]] + hechos
    p = WEB / "_data/herramientas.yml"
    t = p.read_text(encoding="utf-8")
    i = t.index("id: vexo")
    m = re.compile(r"idiomas: \[[^\]]*\]").search(t, i)
    t = t[:m.start()] + "idiomas: [" + ", ".join(todos) + "]" + t[m.end():]
    p.write_text(t, encoding="utf-8", newline="\n")
    print(f"Generados {len(hechos)} idiomas: {' '.join(hechos)}" + (f" · {errores} con fallos" if errores else ""))
    return 1 if errores else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    directorio = TRADUCCIONES
    if "--dir" in args:
        directorio = Path(args[args.index("--dir") + 1])
    if args and args[0] == "fuente":
        aTraducir = traducibles(ingles())
        directorio.mkdir(parents=True, exist_ok=True)
        (directorio / "_en_traducir.json").write_text(json.dumps(aTraducir, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(aTraducir)} textos, {sum(len(v) for v in aTraducir.values())} caracteres → {directorio / '_en_traducir.json'}")
        return 0
    if args and args[0] == "generar":
        return generar(directorio)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
