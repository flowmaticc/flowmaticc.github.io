"""Sección de Ba-Thoot, el widget de Bluetooth (/ba-thoot/): textos, páginas e imágenes en los 54 idiomas de Vexo.

    python _herramientas/bluetooth.py textos              comprueba bluetooth/<código>.txt y genera
                                                          _data/bluetooth/<código>.yml y las 3 páginas de cada idioma
    python _herramientas/bluetooth.py capturas <carpeta>  convierte las capturas del programa a img/bluetooth/<código>/
                                                          (las guarda «cargo test shots», ver src/app/shots.rs)

Los textos van uno por línea, en el orden de bluetooth/_claves.txt, y sin el nombre de la aplicación. {settings},
{no_battery}, {hold_sound} y {offline} son textos del programa: se copian de sus idiomas (--programa, por defecto la carpeta de encima de la web).
El nombre y el enlace de la Store se ponen en _data/herramientas.yml.
"""
import json
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import yaml

WEB = Path(__file__).resolve().parent.parent
TXT = WEB / "_herramientas" / "bluetooth"
RUTA = "ba-thoot"  # la dirección. /bluetooth/, la de antes de tener nombre, redirige aquí
PROGRAMA = Path(sys.argv[sys.argv.index("--programa") + 1]) if "--programa" in sys.argv else WEB.parent
FECHA = date(2026, 12, 31)  # de la política de privacidad: cambiarla con ella

# Código de la web → idioma del programa
APP = dict(p.split(":") for p in """es:esES en:enEN fr:frFR de:deDE pt:ptBR it:itIT zh:zhCN ru:ruRU sq:sqAL hy:hyAM az:azAZ
bn:bnBD bs:bsBA bg:bgBG my:myMM hr:hrHR cs:csCZ da:daDK nl:nlNL et:etEE fil:tlPH fi:fiFI ka:kaGE el:elGR hi:hiIN hu:huHU
id:idID ja:jaJP kk:kkKZ km:kmKH ko:koKR ky:kyKG lo:loLA lv:lvLV lt:ltLT mk:mkMK ms:msMY mr:mrIN nb:nbNO pl:plPL ro:roRO
sr:srLatn si:siLK sk:skSK sl:slSI sv:svSE tg:tgTJ ta:taIN te:teIN th:thTH tr:trTR uk:ukUA uz:uzUZ vi:viVN""".split())
CAPTURAS = ["panel", "barra", "avisos", "aspecto", "pastilla"]
PAGINAS = {"": ("inicio", "default", "bluetooth-body"), "ayuda/": ("ayuda", "default", "bluetooth-ayuda-body"),
           "privacidad/": ("privacidad", "legal-v2", "bluetooth-privacidad-body")}


def lineas(p):
    return [x for x in p.read_text(encoding="utf8").split("\n") if x.strip()]


def marcas(s):
    return sorted(re.findall(r"\{\w+\}", s))


def programa(codigo):
    t = dict(x.split("=", 1) for x in lineas(PROGRAMA / "idiomas" / f"{APP[codigo]}.txt") if "=" in x and x[0] != "#")
    return {k: t[k].replace("\u200b", "") for k in ("settings", "no_battery", "hold_sound", "offline")}


def demo(codigo):
    """Los textos del panel interactivo (js/demo-ba-thoot.js), todos del programa."""
    t = {k: v.replace("\u200b", "") for k, v in (x.split("=", 1) for x in lineas(PROGRAMA / "idiomas" / f"{APP[codigo]}.txt") if "=" in x and x[0] != "#")}
    modo = next(p[4].strip() for p in (x.split("|") for x in lineas(PROGRAMA / "idiomas" / "lista.txt")) if p[0].strip() == APP[codigo])
    d = {"pct": {"s": "#\u00a0%", "p": "%#", "q": "%\u00a0#"}.get(modo, "#%"), "par": {"fr": "$\u00a0: #", "zh": "$：#", "ja": "$：#"}.get(codigo, "$: #")}
    d.update((a, t[b]) for a, b in (p.split(":") for p in """conectar:connect desconectar:disconnect conectado:connected auriculares:headphones mandos:gamepads
        raton:input bateria:battery baja:low_battery ultimo:last_level formato:format tono:tone fondo:ground oscuro:dark claro:light columna:column nada:nothing_on""".split()))
    d["formatos"] = [t[k] for k in ("frame", "bar", "grid", "fill", "console")]
    d["tonos"] = [t[k] for k in ("lime", "cyan", "amber", "violet", "white", "green")]
    return d


def arbol(plano):
    raiz = {}
    for clave, valor in plano.items():
        *partes, ultima = clave.split(".")
        nodo = raiz
        for p in partes:
            nodo = nodo.setdefault(p, {})
        nodo[ultima] = valor

    def listas(n):
        if not isinstance(n, dict):
            return n
        n = {k: listas(v) for k, v in n.items()}
        return list(n.values()) if all(k.isdigit() for k in n) else n
    return listas(raiz)


def revisar(codigo, claves, base):
    """Los fallos de una traducción."""
    t = lineas(TXT / f"{codigo}.txt")
    if len(t) != len(claves):
        return [f"{codigo}: {len(t)} líneas en vez de {len(claves)}"]
    mal = []
    for k, a, b in zip(claves, base, t):
        if marcas(a) != marcas(b):
            mal.append(f"{codigo} {k}: {marcas(b)} en vez de {marcas(a)}")
        if a == b and codigo != "en" and len(a) > 14:
            mal.append(f"{codigo} {k}: sin traducir")
        # Las cifras tienen que ser las mismas
        if k.endswith(("text", ".a", "_1", "_3")) and codigo not in ("es", "en"):
            n = lambda s: sorted(re.findall(r"\d+", s))
            if n(a) != n(b):
                mal.append(f"{codigo} {k}: cifras {n(b)} en vez de {n(a)}")
        if re.search(r"[<>]|\s$|^\s", b):
            mal.append(f"{codigo} {k}: espacios o etiquetas")
    return mal


def textos():
    from babel.dates import format_date
    claves, base = lineas(TXT / "_claves.txt"), lineas(TXT / "en.txt")
    hay = [c for c in APP if (TXT / f"{c}.txt").exists()]
    mal = [m for c in hay for m in revisar(c, claves, base)]
    if mal:
        sys.exit("\n".join(mal))
    (WEB / "_data" / "bluetooth").mkdir(exist_ok=True)
    ficha = next(h for h in yaml.safe_load((WEB / "_data" / "herramientas.yml").read_text(encoding="utf8")) if h["id"] == "bluetooth")
    marca = ficha["nombre"]
    for c in hay:
        app = programa(c)
        t = [re.sub(r"\{(\w+)\}", lambda m: app[m[1]], x) for x in lineas(TXT / f"{c}.txt")]
        d = dict(zip(claves, t))
        d["priv.dia"] = format_date(FECHA, "long", locale={"sr": "sr_Latn", "az": "az_Latn", "uz": "uz_Latn", "bs": "bs_Latn"}.get(c, c))
        datos = arbol(d)
        datos["tarjeta"] = {"titulo": f"{d['hero.title_pre']} {d['hero.title_highlight']}".rstrip(".。।"), "lema": d["producto.title"],
                            "desc": d["hero.copy_1"], "puntos": [d[f"producto.items.{i}.title"] for i in (1, 2, 4)]}
        datos["demo"] = demo(c)
        alto = WEB / "_herramientas" / "bluetooth" / "_medidas.json"
        datos["alto"] = json.loads(alto.read_text())[c] if alto.exists() else {}
        aviso = f"# Generado por _herramientas/bluetooth.py: los cambios, en _herramientas/bluetooth/{c}.txt\n"
        (WEB / "_data" / "bluetooth" / f"{c}.yml").write_text(aviso + yaml.safe_dump(datos, allow_unicode=True, sort_keys=False, width=10**6), encoding="utf8", newline="\n")
        raiz = "" if c == "es" else f"{c}/"
        titulo = f"{d['hero.title_pre']} {d['hero.title_highlight']}".rstrip(".。।")
        inicio = f"{marca} · {titulo}"
        for ruta, (sub, layout, cuerpo) in PAGINAS.items():
            nombre = {"": inicio, "ayuda/": f"{d['faq.kicker']} · {marca}", "privacidad/": f"{d['priv.title']} · {marca}"}[ruta]
            cab = {"layout": layout, "lang": c, "design": "v2", "seccion": "bluetooth", "subseccion": sub,
                   "title": f"{nombre} · Flowmaticc", "description": d["hero.copy_1"] if not ruta else d["priv.resumen"] if "priv" in ruta else d["producto.title"],
                   "canonical": f"https://flowmaticc.github.io/{raiz}{RUTA}/{ruta}", "og_image": "/img/bluetooth/og-bluetooth.png",
                   "hreflang_langs": hay}
            p = WEB / raiz / RUTA / ruta / "index.html"
            p.parent.mkdir(parents=True, exist_ok=True)
            y = yaml.safe_dump(cab, allow_unicode=True, sort_keys=False, width=10**6, default_flow_style=None)
            p.write_text(f"---\n{y}---\n{{% include pages/{cuerpo}.html %}}\n", encoding="utf8", newline="\n")
    print(len(hay), "idiomas;", "faltan" if len(hay) < len(APP) else "completo", *[c for c in APP if c not in hay])


def leer(p):
    """Una captura del programa: ancho, alto y píxeles BGRA con el color ya multiplicado."""
    import numpy as np
    from PIL import Image
    b = Path(p).read_bytes()
    w, h = struct.unpack("<ii", b[:8])
    a = np.frombuffer(b, np.uint8, offset=8).reshape(h, w, 4).astype(np.float32)
    al = a[..., 3:4]
    rgb = np.where(al > 0, np.minimum(255, a[..., 2::-1] * 255 / np.maximum(al, 1)), 0)
    return Image.fromarray(np.concatenate([rgb, al], 2).round().astype(np.uint8), "RGBA")


def convertir(tarea):
    codigo, origen = tarea
    d = WEB / "img" / "bluetooth" / codigo
    d.mkdir(parents=True, exist_ok=True)
    m = {}
    for n in CAPTURAS:
        i = leer(Path(origen) / f"{APP[codigo]}.{n}.raw")
        i.save(d / f"{n}.webp", lossless=True, method=6)
        m[n] = i.height // 2
        if n == "pastilla":
            m["pastilla_ancho"] = i.width // 2
    return codigo, m


def compartir(origen):
    """La imagen de los enlaces compartidos: sin nombre ni texto, vale para todos los idiomas."""
    import numpy as np
    from PIL import Image
    y, x = np.mgrid[0:630, 0:1200]
    k = np.clip(1 - np.hypot((x - 1200) / 800, (y - 630) / 560), 0, 1)[..., None]
    f = Image.fromarray((np.array([15, 19, 18]) * (1 - k) + np.array([58, 77, 34]) * k).round().astype(np.uint8), "RGB")
    for n, ancho, izq, arriba in (("pastilla", 560, 60, 235), ("panel", 500, 650, 11)):
        i = leer(Path(origen) / f"enEN.{n}.raw")
        i = i.resize((ancho, round(i.height * ancho / i.width)), Image.LANCZOS)
        f.paste(i, (izq, arriba), i)
    f.save(WEB / "img" / "bluetooth" / "og-bluetooth.png", optimize=True)


def capturas(origen):
    with ProcessPoolExecutor(6) as e:
        m = dict(e.map(convertir, [(c, origen) for c in APP]))
    compartir(origen)
    (TXT / "_medidas.json").write_text(json.dumps(m, indent=0), encoding="utf8", newline="\n")
    print(len(m), "idiomas,", sum(p.stat().st_size for p in (WEB / "img" / "bluetooth").rglob("*.webp")) // 1000, "kB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["textos"]:
        textos()
    elif sys.argv[1:2] == ["capturas"]:
        capturas(sys.argv[2])
    else:
        sys.exit(__doc__)
