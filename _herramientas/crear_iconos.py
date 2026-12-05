"""Icono de Flowmaticc (cuadrado lima con «/») en todos los tamaños.
Uso: python _herramientas/crear_iconos.py   (desde la raíz de la web)"""
from PIL import Image, ImageDraw


def icono(n, margen=0.0):
    s = n * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = int(s * margen)
    d.rectangle([m, m, s - m - 1, s - m - 1], fill="#caff33")
    k = (s - 2 * m) / 64
    barra = [(38.5, 12), (45.5, 12), (25.5, 52), (18.5, 52)]   # igual que img/marca/favicon.svg
    d.polygon([(m + x * k, m + y * k) for x, y in barra], fill="#111111")
    return im.resize((n, n), Image.LANCZOS)


for n, f in [(180, "apple-touch-icon.png"), (192, "icono-192.png"), (512, "icono-512.png"), (32, "favicon-32.png")]:
    icono(n).save("img/marca/" + f)
icono(512, 0.1).save("img/marca/icono-maskable-512.png")
icono(256).save("favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
