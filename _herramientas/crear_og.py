"""Imágenes para compartir (og) de Flowmaticc y sus herramientas, con Edge (o Chromium) sin ventana.
Uso: python _herramientas/crear_og.py <carpeta de la web> [nombres…]
Sin nombres crea todas; con nombres (p. ej. og_garbillo_es) solo esas.
Otro navegador: variable de entorno NAVEGADOR."""
import os, pathlib, subprocess, sys
D=os.path.dirname(os.path.abspath(__file__)); WEB=sys.argv[1]
EDGE=os.environ.get("NAVEGADOR") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BASE="""<!doctype html><meta charset=utf-8>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box;margin:0;padding:0}html,body{width:1200px;height:630px;overflow:hidden}
body{background:#101010;color:#f4f4ef;font-family:Manrope,sans-serif;position:relative}
.rej{position:absolute;inset:0;background-image:linear-gradient(#1a1a18 1px,transparent 1px),linear-gradient(90deg,#1a1a18 1px,transparent 1px);background-size:40px 40px;opacity:.5}
.circ{position:absolute;width:760px;height:760px;right:-300px;top:-260px;border:1px solid rgba(202,255,51,.12);border-radius:50%}
.marca{display:flex;align-items:center;gap:14px;font-weight:800;font-size:26px;letter-spacing:-.04em}
.m{width:46px;height:46px;display:grid;place-items:center;background:#caff33;color:#111;font-family:'DM Mono',monospace;font-size:24px}
.ceja{font-family:'DM Mono',monospace;color:#caff33;font-size:15px;letter-spacing:.15em;text-transform:uppercase}
h1{font-size:82px;font-weight:800;letter-spacing:-.065em;line-height:.92}h1 span{color:#caff33}
.chip{font-family:'DM Mono',monospace;font-size:14px;letter-spacing:.08em;text-transform:uppercase;border:1px solid #2d2d29;padding:9px 13px;color:#f4f4ef;background:#101010}
.url{font-family:'DM Mono',monospace;color:#5f5f5a;font-size:15px}
/* popup real de Vexo */
.pop{background:rgba(32,32,48,.97);border:1px solid #3a3a52;border-radius:16px;padding:6px;font-family:'Segoe UI Variable Text','Segoe UI',sans-serif;box-shadow:0 30px 70px rgba(0,0,0,.6);width:400px}
.f{display:flex;align-items:center;height:42px;padding:0 12px;border-radius:8px;color:#E8EAF0;font-size:18px;margin-bottom:2px}
.f.s{background:#0078D4;color:#fff}.b{width:24px;height:21px;display:grid;place-items:center;color:#fff;font:700 12px 'Segoe UI';margin-right:9px}
.s .b{background:#1A4A8A!important}.c{margin-left:auto;color:#7A7D8E;font-size:14px}.s .c{color:#C8D8F0}
.mail{background:#fff;color:#202124;width:470px;font-family:'Segoe UI',sans-serif;box-shadow:0 30px 70px rgba(0,0,0,.5)}
.mail .t{background:#f2f2f2;padding:12px 18px;font-weight:600;font-size:17px}.mail .h{padding:10px 18px;border-bottom:1px solid #e8e8e8;color:#5f6368;font-size:15px}
.mail .cu{padding:18px;font-size:18px;height:200px}.cur{display:inline-block;width:2px;height:22px;background:#202124;vertical-align:-4px}
</style><body><div class=rej></div><div class=circ></div>%s</body>"""
POP="""<div class=pop>
<div class="f s"><span class=b style="background:#1565C0">W</span>Presupuesto estándar<span class=c>Ventas</span></div>
<div class=f><span class=b style="background:#0F766E">P</span>Seguimiento de pedido<span class=c>Ventas</span></div>
<div class=f><span class=b style="background:#B45309">F</span>Firma: Comercial<span class=c>_Firmas</span></div>
<div class=f><span class=b style="background:#1A6B3C">O</span>Respuesta reclamación<span class=c>Clientes</span></div></div>"""
VEXO="""<div style="position:absolute;left:72px;top:74px" class=marca><span class=m>/</span>Flowmaticc</div>
<div style="position:absolute;left:72px;top:190px;width:560px"><div class=ceja>/ vexo · windows · gratis</div>
<h1 style="margin-top:22px">Escribe <span>/</span> y tu plantilla <span>aparece.</span></h1>
<div style="display:flex;gap:8px;margin-top:34px"><span class=chip style="background:#caff33;color:#111;border-color:#caff33">DOCX · ODT · TXT</span><span class=chip>Firmas</span><span class=chip>100 % local</span></div></div>
<div style="position:absolute;left:660px;top:110px" class=mail><div class=t>Nuevo mensaje</div><div class=h>Para: marta@cliente.es</div><div class=cu>Hola Marta,<br><br>/presu<span class=cur></span></div></div>
<div style="position:absolute;left:720px;top:330px">%s</div>
<div style="position:absolute;left:72px;bottom:44px" class=url>flowmaticc.github.io/vexo</div>""".replace("%s", POP)
FLOW="""<div style="position:absolute;left:72px;top:74px" class=marca><span class=m>/</span>Flowmaticc</div>
<div style="position:absolute;left:72px;top:180px;width:780px"><div class=ceja>/ herramientas gratuitas</div>
<h1 style="margin-top:22px;font-size:76px">Herramientas pequeñas <span>para tareas concretas.</span></h1></div>
<div style="position:absolute;left:72px;top:500px;display:flex;gap:10px">
<span class=chip style="background:#caff33;color:#111;border-color:#caff33">Vexo · Windows</span><span class=chip>Garbillo · Android</span><span class=chip>Google Auth Extractor</span></div>
<div style="position:absolute;right:72px;bottom:44px" class=url>flowmaticc.github.io</div>
<div style="position:absolute;right:90px;top:120px;width:200px;height:200px;background:#caff33;display:grid;place-items:center;font-family:'DM Mono',monospace;font-size:120px;color:#111;transform:rotate(0deg)">/</div>"""
def img(ruta): return pathlib.Path(WEB,'img',*ruta.split('/')).resolve().as_uri()
def ficha(ceja, titulo, chips, ruta, visual):
    chips=''.join(f'<span class=chip{" style=background:#caff33;color:#111;border-color:#caff33" if i==0 else ""}>{c}</span>' for i,c in enumerate(chips))
    return f"""<div style="position:absolute;left:72px;top:74px" class=marca><span class=m>/</span>Flowmaticc</div>
<div style="position:absolute;left:72px;top:170px;width:640px"><div class=ceja>{ceja}</div>
<h1 style="margin-top:22px;font-size:66px;line-height:.98">{titulo}</h1>
<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:34px">{chips}</div></div>
{visual}<div style="position:absolute;left:72px;bottom:44px" class=url>flowmaticc.github.io/{ruta}</div>"""
def movil(ruta): return f'<img src="{img(ruta)}" style="position:absolute;left:800px;top:70px;width:320px;border-radius:26px;border:1px solid #2d2d29;box-shadow:0 30px 70px rgba(0,0,0,.6)">'
def ventana(ruta): return f'<img src="{img(ruta)}" style="position:absolute;left:750px;top:70px;width:400px;border-radius:10px;box-shadow:0 30px 70px rgba(0,0,0,.6)">'
def icono(ruta): return f'<img src="{img(ruta)}" style="position:absolute;right:100px;top:190px;width:250px;height:250px">'

HERRAMIENTAS={
 'garbillo':('bloqueador',{
  'es':('/ garbillo · android · gratis','Adiós a los anuncios y a las <span>webs peligrosas.</span>',['Sin root','Código abierto','Nada sale del móvil']),
  'en':('/ garbillo · android · free','Goodbye ads and <span>dangerous sites.</span>',['No root','Open source','Nothing leaves the phone'])},
  lambda l: movil('bloqueador/inicio.webp')),
 'qr-flow':('qr-flow',{
  'es':('/ qr-flow · android · gratis','Lee códigos QR sin miedo a las <span>estafas.</span>',['Sin Internet','Código abierto','Historial cifrado']),
  'en':('/ qr-flow · android · free','Scan QR codes without fear of <span>scams.</span>',['No internet','Open source','Encrypted history'])},
  lambda l: movil('qr-flow/'+('en/' if l=='en' else '')+'resultado-peligroso.webp')),
 'mobile-login':('mobile-login',{
  'es':('/ mobilelogin · linux + android · gratis','Entra en Linux con la <span>huella de tu móvil.</span>',['GNOME · sudo · SSH','Sin nube','Código abierto']),
  'en':('/ mobilelogin · linux + android · free','Sign in to Linux with your <span>phone’s fingerprint.</span>',['GNOME · sudo · SSH','No cloud','Open source'])},
  lambda l: icono('mobile-login/icono.svg')),
 'google-auth':('google-auth-extractor',{
  'es':('/ google auth extractor · gratis','Saca tus códigos 2FA de <span>Google Authenticator.</span>',['TXT · Aegis · 2FAS · CSV','Código abierto','Sin conexión']),
  'en':('/ google auth extractor · free','Get your 2FA codes out of <span>Google Authenticator.</span>',['TXT · Aegis · 2FAS · CSV','Open source','Offline'])},
  lambda l: ventana('google-auth-extractor/'+('screenshot4_enEN.png' if l=='en' else 'screenshot2.png'))),
}

def render(nombre, cuerpo, salida):
    if sys.argv[2:] and nombre not in sys.argv[2:]: return
    html=os.path.join(D,nombre+'.html'); open(html,'w',encoding='utf-8').write(BASE.replace('%s',cuerpo))
    subprocess.run([EDGE,'--headless=new',*(['--no-sandbox'] if os.name!='nt' else []),'--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--virtual-time-budget=5000',f'--screenshot={salida}','--window-size=1200,630',pathlib.Path(html).resolve().as_uri()],capture_output=True,timeout=90)
    os.remove(html)
    print(nombre, os.path.exists(salida))
render('og_vexo',VEXO,os.path.join(WEB,'img','vexo','og-vexo.png'))
render('og_flowmaticc',FLOW,os.path.join(WEB,'img','marca','og-flowmaticc.png'))
for ident,(carpeta,textos,visual) in HERRAMIENTAS.items():
    for l,(ceja,titulo,chips) in textos.items():
        ruta=('en/' if l=='en' else '')+('google-auth-extractor' if ident=='google-auth' else ident)
        render(f'og_{ident}_{l}',ficha(ceja,titulo,chips,ruta,visual(l)),os.path.join(WEB,'img',carpeta,f'og-{ident}-{l}.png'))
