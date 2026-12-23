"""Capa de rutas pintadas según el tiempo sumando los hospitales vecinos (misma simbología que 02_qgis_mapa.py).
Se dibuja con cairo porque la compu con QGIS no estaba conectada; usa la extensión de capas/extension.json."""
import json, numpy as np, geopandas as gpd, cairocffi as cairo
E = json.load(open('capas/extension.json'))['rutas']; W, H = E['w'], E['h']; k = W / (E['xmax'] - E['xmin'])
def P(x, y): return (x - E['xmin']) * k, (E['ymax'] - y) * k
CL = [(0, 30, '#F2B705'), (30, 60, '#E8861A'), (60, 90, '#D7262E'), (90, 120, '#8E1B22'), (120, 9999, '#141414')]
mm = 300 / 25.4
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
for col, nombre in (('minv', 'rutas_con_vecinas.png'),):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    r = gpd.read_file('datos/rutas_tiempo_con_vecinas.geojson').to_crs(5347)
    r['o'] = r.fuente.map({'terciaria': 0, 'provincial': 1, 'nacional': 2}); r = r.sort_values('o')
    for _, f in r.iterrows():
        cc_ = next(cc for a, b, cc in CL if a <= f[col] < b); w = {'nacional': .9, 'provincial': .6}.get(f.fuente, .22) * mm
        for ln in (f.geometry.geoms if f.geometry.geom_type == 'MultiLineString' else [f.geometry]):
            q = np.asarray(ln.coords)
            if len(q) < 2: continue
            c.move_to(*P(*q[0]))
            for x, y in q[1:]: c.line_to(*P(x, y))
        c.set_source_rgb(*rgb(cc_)); c.set_line_width(w); c.stroke()
    s.write_to_png('capas/' + nombre); print(nombre)
