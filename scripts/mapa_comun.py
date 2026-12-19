"""Piezas del mapa #06 que comparten el carrusel y las historias: capas de QGIS, hospitales y rótulos."""
import json, pandas as pd, geopandas as gpd
from pyproj import Transformer
from comun import *
E = json.load(open('capas/extension.json'))['rutas']
CLASES = [('#F2B705', 'menos de 30 min'), ('#E8861A', '30 min a 1 h'), ('#D7262E', '1 h a 1 h 30'), ('#8E1B22', '1 h 30 a 2 h'), ('#141414', 'más de 2 h')]
tr = Transformer.from_crs(4326, 5347, always_xy=True)
res = json.load(open('datos/resumen.json'))
hosp = pd.read_csv('datos/hospitales.csv'); h3 = hosp[hosp.nivel == 'III']
loc = gpd.read_file('datos/localidades_tiempo.geojson')
def hm(m):
    m = int(round(m)); h, r = divmod(m, 60)
    return f'{m} min' if h == 0 else (f'{h} h' if r == 0 else f'{h} h {r:02d}')
def tiempo(nombre): return float(loc[loc.fna == nombre].min3.iloc[0])
class Mapa:
    """Ubica el mapa en la página: x0, y0 = esquina; ancho en px de la página."""
    def __init__(s, x0, y0, ancho): s.x0, s.y0, s.k = x0, y0, ancho / E['w']; s.w = ancho; s.h = E['h'] * s.k
    def P(s, x, y): return s.x0 + (x - E['xmin']) / (E['xmax'] - E['xmin']) * s.w, s.y0 + (E['ymax'] - y) / (E['ymax'] - E['ymin']) * s.h
    def G(s, lon, lat): return s.P(*tr.transform(lon, lat))
    def capas(s, clip=None):
        c = f' clip-path="url(#{clip})"' if clip else ''
        o = [f'<g inkscape:groupmode="layer" inkscape:label="Mapa (QGIS)"{c}>']
        for nom, extra in (('provincias', ''), ('agua', ' filter="url(#desgaste_suave)"'), ('rutas', '')):
            o.append(f'<image x="{s.x0:.1f}" y="{s.y0:.1f}" width="{s.w:.1f}" height="{s.h:.1f}" xlink:href="{b64("capas/" + nom + ".png")}"{extra}/>')
        return ''.join(o) + '</g>'
    def hospitales(s, r=11):
        o = ['<g inkscape:groupmode="layer" inkscape:label="Hospitales de alta complejidad">']
        hechos = []
        for _, h in h3.iterrows():
            x, y = s.G(h.lon, h.lat)
            if any(abs(x - a) < r * 1.6 and abs(y - b) < r * 1.6 for a, b in hechos): continue   # en una misma ciudad se superponen: uno solo
            hechos.append((x, y)); o.append(cruz(x, y, r))
        return ''.join(o) + '</g>'
def cruz(x, y, r):
    a = r * 0.55; b = r * 0.17
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{CARTA}" stroke="{TINTA}" stroke-width="{r*0.22:.1f}"/>'
            f'<path d="M{x-a:.1f},{y-b:.1f}h{a-b:.1f}v{-(a-b):.1f}h{2*b:.1f}v{a-b:.1f}h{a-b:.1f}v{2*b:.1f}h{-(a-b):.1f}v{a-b:.1f}h{-2*b:.1f}v{-(a-b):.1f}h{-(a-b):.1f}z" fill="{ROJO}"/>')
CIUDADES = {'Reconquista': (-59.6580, -29.1574, 'der'), 'Rafaela': (-61.5007, -31.2442, 'izq'), 'Santa Fe': (-60.7275, -31.6250, 'izq'),
            'Rosario': (-60.6600, -32.9450, 'izq'), 'Venado Tuerto': (-61.9629, -33.7362, 'der')}
LEJOS = [('Gato Colorado', 'der'), ('Villa Minetti', 'izq'), ('Tostado', 'izq'), ('San Javier', 'der'), ('Ceres', 'izq')]
def rotulos(m, s_ciudad, s_lejos, lejos=True, dxc=18, sin=()):
    o = ['<g inkscape:groupmode="layer" inkscape:label="Rótulos">']
    for n, (lon, lat, lado) in CIUDADES.items():
        x, y = m.G(lon, lat); dx = dxc if lado == 'der' else -dxc
        o.append(T(n.upper(), x + dx, y + s_ciudad * 0.35, s_ciudad, CP, TINTA, 'start' if lado == 'der' else 'end', halo=PAPEL))
    if lejos:
        for n, lado in LEJOS:
            if n in sin: continue
            q = loc[loc.fna == n].geometry.iloc[0]; x, y = m.G(q.x, q.y)
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s_lejos*0.22:.1f}" fill="{TINTA}" stroke="{PAPEL}" stroke-width="1.5"/>')
            dx = 10 if lado == 'der' else -10; an = 'start' if lado == 'der' else 'end'
            o.append(T(n, x + dx, y - 2, s_lejos, FM, TINTA, an, halo=PAPEL))
            o.append(T(hm(tiempo(n)), x + dx, y + s_lejos * 1.05, s_lejos, FM, ROJO, an, halo=PAPEL))
    return ''.join(o) + '</g>'
def leyenda(x, y, s, gap, ancho_linea=46):
    o = []
    for i, (c, t) in enumerate(CLASES):
        yy = y + i * gap
        o.append(f'<rect x="{x}" y="{yy - s*0.45:.1f}" width="{ancho_linea}" height="{s*0.32:.1f}" fill="{c}"/>' + T(t, x + ancho_linea + 14, yy, s, FM, TINTA))
    yy = y + len(CLASES) * gap
    o.append(cruz(x + 14, yy - s * 0.33, s * 0.55) + T('Hospital público de alta complejidad', x + ancho_linea + 14, yy, s, FM, TINTA))
    return ''.join(o), yy
