"""Suma marcas nuevas al portfolio desde una copia local de la carpeta PORTFOLIO del Drive.
    python3 scripts/sumar_marcas.py <carpeta>
Optimiza fotos y videos a assets/proyectos/<n>/, arma la miniatura y las agrega primeras en detalle.js.
Volver a correrlo reemplaza la misma marca. Después: generar_paginas.py."""
import json, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = Path(sys.argv[1])
A, N, T = 'AROHA ´portfolio_Mesa de trabajo 1 copia', 'NO SENSE_Portfolio_Mesa de trabajo 1 copia', 'THE COOKIE WAY portfolio bullet_Mesa de trabajo 1 copia'
# (número de carpeta, marca, texto, portada, piezas en orden) — la primera de la lista queda primera en la web
MARCAS = [
 (50, 'AROHA', 'Renovamos la identidad visual de Aroha, comercio mayorista y minorista. El rebranding abarcó un nuevo logotipo, el sistema cromático y tipográfico, los patrones y las aplicaciones de marca.\nTambién nos encargamos del diseño de las piezas para sus redes sociales, con un lenguaje cercano, colorido y fácil de reconocer.',
  f'{A}.jpg', [f'{A} 3.jpg', 'aroha video.mp4', 'LOGOS.mov', f'{A} 10.jpg', f'{A} 11.jpg', f'{A} 12.jpg', f'{A} 16.jpg', 'AROHA ´portfoli so_Mesa de trabajo 1 copia 16.jpg', f'{A} 13.jpg', 'bullet portfolio.mov', f'{A} 15.jpg']),
 (49, 'NO SENSE', 'Creamos la identidad visual de No Sense, una marca de fiestas. Desarrollamos el logotipo y sus variantes, el sistema cromático y tipográfico y los patrones que le dan carácter propio.\nLa llevamos a sus redes sociales y al material corpóreo: cartelería, botellas, vasos e indumentaria.',
  f'{N}.jpg', [f'{N} 3.jpg', 'video no sense.mp4', 'variantes.mp4', 'apli.mp4', f'{N} 10.jpg', 'No Sense, mosaico.mp4', f'{N} 11.jpg', 'corporeo.mp4', 'final no sense.mp4']),
 (48, 'DE LEÓN MEDINA', 'Acompañamos a DLM, grupo distribuidor de materiales para la construcción con más de 25 años de trayectoria.\nGestionamos sus redes sociales, nos encargamos del diseño de sus piezas gráficas y corporativas y desarrollamos contenido audiovisual junto a Trigger Creators para mostrar su operación logística y a su equipo.',
  'PORTFOLIO WEB DLM.png', ['PORTFOLIO WEB DLM-02.png', 'PORTFOLIO WEB DLM-03.png', 'PORTFOLIO WEB DLM-04.png', 'PORTFOLIO WEB DLM-05.png', 'PORTFOLIO WEB DLM-06.png', 'PORTFOLIO DLM (1).mp4', 'PORTFOLIO WEB DLM-07.png', 'PORTFOLIO WEB DLM-08.png']),
 (47, 'THE COOKIE WAY', 'Nos encargamos del diseño del sistema de packaging integral de The Cookie Way, pastelería artesanal profesional: una misma línea gráfica para tortas, postres, budines, porciones y cubanitos.\nTambién creamos las piezas para sus redes sociales, donde el producto es siempre el protagonista.',
  f'{T}.jpg', [f'{T} 3.jpg', f'{T} 2.jpg', f'{T} 4.jpg', 'PACKAGING.mp4', 'ITEMS.mp4', 'productos.mp4', f'{T} 12.jpg', f'{T} 11.jpg', 'placas redes.mp4', f'{T} 13.jpg', 'final.mp4']),
 (46, 'ALBERTO', 'Desarrollamos el universo visual de Alberto, una hamburguesería donde la cocina se cuenta como un experimento.\nNos encargamos del diseño de la cartelería y las pantallas del local, la carta y el packaging, y gestionamos sus redes sociales con ilustraciones, piezas gráficas y contenido audiovisual propios de la marca.',
  'PORTADA.png', ['PORTFOLIO WEB ALBERTO-02.png', 'PORTFOLIO WEB ALBERTO-03.png', 'PORTFOLIO WEB ALBERTO-04.png', 'Diseño sin título (11).mp4', 'PORTFOLIO WEB ALBERTO-05.png', 'PORTFOLIO ALBERTO-ORDEN.mp4', 'PORTFOLIO WEB ALBERTO-06.png', 'Diseño sin título (9).mp4', 'PORTFOLIO ALBERTO-ORDEN (2).png', 'PACKAGING/Packaging_Alberto_360_abierta.mp4', 'PACKAGING/Imagen de ChatGPT 14 dic 2026, 09_20_43 a.m-3.png', 'PORTFOLIO WEB ALBERTO-07.png', 'PORTFOLIO WEB ALBERTO-08.png', 'PORTFOLIO WEB ALBERTO-10.png', 'PORTFOLIO WEB ALBERTO.png']),
]
nfc = lambda s: unicodedata.normalize('NFC', s)
def buscar(marca, rel):
    for p in ORIGEN.rglob('*'):
        if nfc(str(p.relative_to(ORIGEN))) == nfc(f'{marca}/{rel}'): return p
    raise SystemExit(f'falta {marca}/{rel}')
def foto(o, d, ancho=1800, recorte=None):
    i = Image.open(o); i.draft('RGB', (ancho * 2, ancho * 2)); i = i.convert('RGBA')
    b = Image.new('RGB', i.size, 'white'); b.paste(i, mask=i.split()[3])
    if recorte: b = ImageOps.fit(b, recorte, Image.LANCZOS)
    else: b.thumbnail((ancho if b.width > b.height * 1.15 else 1200, 9999), Image.LANCZOS)
    b.save(d, quality=84, optimize=True, progressive=True); return b.size
def video(o, d):
    j = json.loads(subprocess.run(['ffprobe', '-v', '0', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', o], capture_output=True, text=True, check=True).stdout)['streams'][0]
    w, h = j['width'], j['height']; vf = ''
    if 1.3 < h / w < 1.4: vf = f'crop={w}:{w * 5 // 4},'; h = w * 5 // 4       # 3:4 -> 4:5, para que empareje con la foto de al lado
    W = min(w, 1600 if w > h * 1.15 else 900); H = round(W * h / w / 2) * 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-an', '-vf', f'{vf}scale={W}:{H},fps=30', '-c:v', 'libx264', '-crf', '25', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', d], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1', '-i', d, '-frames:v', '1', '-q:v', '3', str(d).replace('.mp4', '-poster.jpg')], check=True)
    return W, H
tareas, nuevas = [], []
with ThreadPoolExecutor(5) as ex:
    for n, marca, texto, portada, piezas in MARCAS:
        c = f'assets/proyectos/{n}'; (RAIZ / c).mkdir(parents=True, exist_ok=True); media = []
        po = buscar(marca, portada)
        ex.submit(foto, po, RAIZ / c / 'portada.jpg', 1800, (1800, 1012)); ex.submit(foto, po, RAIZ / f'assets/portfolio/p{n}.jpg', 960, (960, 600))
        for k, rel in enumerate(piezas, 1):
            o = buscar(marca, rel); v = o.suffix.lower() in ('.mp4', '.mov'); src = f'{c}/{k:02d}.{"mp4" if v else "jpg"}'
            m = {'t': 'v' if v else 'i', 'id': f'drive:{rel}', 'src': src}
            if v: m['poster'] = f'{c}/{k:02d}-poster.jpg'
            tareas.append((m, ex.submit(video if v else foto, o, RAIZ / src))); media.append(m)
        s = unicodedata.normalize('NFKD', marca).encode('ascii', 'ignore').decode().lower().replace(' ', '-')
        nuevas.append({'name': marca, 'img': f'assets/portfolio/p{n}.jpg', 'desc': texto, 'media': media, 'cover': '', 'slug': s, 'cover_src': f'{c}/portada.jpg'})
    for m, t in tareas: m['w'], m['h'] = t.result()
f = RAIZ / 'assets/portfolio/detalle.js'; t = f.read_text()
D = json.loads(t[t.index('['):t.rindex(']') + 1]); nom = {p['name'] for p in nuevas}
f.write_text(t[:t.index('[')] + json.dumps(nuevas + [p for p in D if p['name'] not in nom], ensure_ascii=False) + t[t.rindex(']') + 1:])
print(len(nuevas), 'marcas,', len(tareas), 'piezas')
