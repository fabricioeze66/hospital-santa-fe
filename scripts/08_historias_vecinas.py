"""PARALELO SUR #06 · historias de seguimiento: nos preguntaron si sumábamos los hospitales de las provincias vecinas.
1: la pregunta y el antes y después en dos mapas. 2: los números."""
import sys, json
sys.path.insert(0, 'scripts')
from mapa_comun import *
from texto_svg import ancho
W, H = 1080, 1920
rv = json.load(open('datos/resumen_con_vecinas.json'))
vec = pd.read_csv('datos/hospitales_vecinas.csv')
lv = gpd.read_file('datos/localidades_con_vecinas.geojson')
def nueva(seed):
    o = inicio(W, H, seed)
    o[0] = o[0].replace('</defs>', '<clipPath id="izq"><rect x="60" y="0" width="470" height="1920"/></clipPath><clipPath id="der"><rect x="550" y="0" width="470" height="1920"/></clipPath></defs>')
    return o
def cab(o, der):
    o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">' + f'<rect x="60" y="232" width="{W-120}" height="3" fill="{TINTA}"/>'
             + T('PARALELO SUR #06', 60, 214, 22, CP, ROJO, track=1) + T(der, W - 60, 214, 22, CP, TINTA, 'end', track=1) + '</g>')
def cruz_vec(x, y, r):
    a = r * 0.55; b = r * 0.17
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{TINTA}" stroke="{CARTA}" stroke-width="{r*0.2:.1f}"/>'
            f'<path d="M{x-a:.1f},{y-b:.1f}h{a-b:.1f}v{-(a-b):.1f}h{2*b:.1f}v{a-b:.1f}h{a-b:.1f}v{2*b:.1f}h{-(a-b):.1f}v{a-b:.1f}h{-2*b:.1f}v{-(a-b):.1f}h{-(a-b):.1f}z" fill="{AMA}"/>')
def hm2(m): return hm(m).replace(' h ', ' h ')

# ============ HISTORIA 1: la pregunta y el antes y después
o = nueva(401); cab(o, 'NOS PREGUNTARON')
# globo con la pregunta
bx, by, bw, bh = 60, 262, 960, 136
o.append('<g inkscape:groupmode="layer" inkscape:label="Pregunta">'
         f'<path d="M{bx},{by} h{bw} v{bh} h-{bw-120} l-46,40 l6,-40 h-{80} z" fill="{CARTA}" stroke="{TINTA}" stroke-width="3"/>')
txt, _ = parrafo('“¿Podrías agregar los de las provincias linderas que estén más cercanos?”', bx + 30, by + 58, 32, FM, TINTA, bw - 60, 42)
o.append(txt + '</g>')
s = 92; y1 = by + bh + 62 + s * 0.8; y2 = y1 + s * 0.8 + 16
o.append('<g inkscape:groupmode="layer" inkscape:label="Título"><g filter="url(#desgaste)">' + T('¿Y SI CRUZAMOS', 60, y1, s, AN, TINTA) + '</g>')
w1 = ancho('EL ', s, AN); w2 = ancho('LÍMITE', s, AN)
o.append(f'<rect x="{60 + w1 - 12:.1f}" y="{y2 - s*0.8 - 12:.1f}" width="{w2 + 24:.1f}" height="{s*0.8 + 24:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('EL LÍMITE?', 60, y2, s, AN, TINTA) + '</g></g>')
my = y2 + 66
mapas = []
for x0, clip, capa, rot in ((60, 'izq', 'rutas', 'SOLO SANTA FE'), (550, 'der', 'rutas_con_vecinas', 'CON LAS VECINAS')):
    m = Mapa(x0, my, 470); mapas.append(m)
    o.append(f'<g inkscape:groupmode="layer" inkscape:label="Mapa {rot.lower()}" clip-path="url(#{clip})">')
    for nom in ('provincias', 'agua', capa): o.append(f'<image x="{m.x0}" y="{m.y0:.1f}" width="{m.w}" height="{m.h:.1f}" xlink:href="{b64("capas/" + nom + ".png")}"/>')
    o.append(m.hospitales(9) + '</g>')
    o.append(f'<rect x="{x0}" y="{my}" width="470" height="{m.h:.1f}" fill="none" stroke="{TINTA}" stroke-width="3"/>')
    o.append(f'<rect x="{x0}" y="{my - 44}" width="{ancho(rot, 24, ST) + 28:.0f}" height="44" fill="{TINTA}"/>' + T(rot, x0 + 14, my - 12, 24, ST, AMA, track=1))
m = mapas[1]
o.append('<g inkscape:groupmode="layer" inkscape:label="Hospitales vecinos" clip-path="url(#der)">')
fuera = []
for _, h in vec.iterrows():
    x, y = m.G(h.lon, h.lat)
    if m.y0 + 12 < y < m.y0 + m.h - 12 and m.x0 + 12 < x < m.x0 + m.w - 12: o.append(cruz_vec(x, y, 10))
    else: fuera.append((h, x, y))
o.append('</g>')
# los que quedan fuera del recuadro: flecha en el borde con el nombre
norte = [h for h, x, y in fuera if y < m.y0]; sur = [h for h, x, y in fuera if y > m.y0 + m.h]
def flecha(xx, yy, arriba, txt, an='middle', dy=0):
    tri = f'<path d="M{xx:.1f},{yy} l-11,20 h22 z" fill="{TINTA}"/>' if arriba else f'<path d="M{xx:.1f},{yy} l-11,-20 h22 z" fill="{TINTA}"/>'
    ty = (yy + 44 if arriba else yy - 30) + dy
    return tri + T(txt, xx + (0 if an == 'middle' else 12 if an == 'start' else -12), ty, 20, FM, TINTA, an, halo=PAPEL)
for h in norte:
    if 'Sáenz' in h.ciudad: o.append(flecha(m.G(h.lon, h.lat)[0], m.y0 + 8, True, 'Sáenz Peña', 'end'))
if any(h.ciudad in ('Resistencia', 'Corrientes') for h in norte): o.append(flecha(m.x0 + m.w - 34, m.y0 + 8, True, 'Resistencia y Corrientes', 'end', dy=30))
for h in sur: o.append(flecha(min(m.G(h.lon, h.lat)[0], m.x0 + m.w - 40), m.y0 + m.h - 8, False, h.ciudad))
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
ly = my + mapas[0].h + 42
for i, (c, t) in enumerate(CLASES):
    x = 60 + i * 192
    o.append(f'<rect x="{x}" y="{ly - 12}" width="34" height="10" fill="{c}"/>' + T(t.replace('menos de ', '- de ').replace('más de ', '+ de '), x + 42, ly, 20, FM, TINTA))
ly2 = ly + 38
o.append(cruz(74, ly2 - 7, 12) + T('hospital santafesino', 96, ly2, 22, FM, TINTA) + cruz_vec(404, ly2 - 7, 12) + T('hospital de otra provincia', 426, ly2, 22, FM, TINTA))
o.append('</g>')
print('historia 1: mapas', round(my), '-', round(my + mapas[0].h), '· leyenda hasta', round(ly2), '· fuera:', [h.ciudad for h, *_ in fuera])
open('diseno/historia_06_4_vecinas_mapas.svg', 'w').write('\n'.join(o) + '</svg>')

# ============ HISTORIA 2: los números
o = nueva(402); cab(o, 'LO CALCULAMOS')
s = 96; y1 = 268 + s * 0.8
o.append('<g inkscape:groupmode="layer" inkscape:label="Título"><g filter="url(#desgaste)">' + T('CAMBIA POCO', 60, y1, s, AN, TINTA) + '</g>')
txt, yt = parrafo('Sumamos 8 hospitales públicos de referencia de Entre Ríos, Chaco, Corrientes, Córdoba y Buenos Aires.', 60, y1 + 60, 30, FM, TINTA, W - 120, 39)
o.append(txt + '</g>')
def fila(y, rot, antes, despues, texto):
    g = [f'<rect x="60" y="{y}" width="{W-120}" height="5" fill="{TINTA}"/>' + T(rot, 60, y + 42, 26, ST, TINTA, track=1)]
    sc = 92; yc = y + 70 + sc * 0.8
    g.append('<g filter="url(#desgaste_suave)">' + T(antes, 60, yc, sc, AN, GRIS) + '</g>')
    xa = 60 + ancho(antes, sc, AN) + 26
    g.append(f'<path d="M{xa},{yc - sc*0.36:.0f} h46 m-16,-14 l16,14 l-16,14" fill="none" stroke="{TINTA}" stroke-width="6"/>')
    xb = xa + 80; wb = ancho(despues, sc, AN)
    g.append(f'<rect x="{xb - 8}" y="{yc - sc*0.8 - 8:.0f}" width="{wb + 16:.0f}" height="{sc*0.8 + 16:.0f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
    g.append('<g filter="url(#desgaste_suave)">' + T(despues, xb, yc, sc, AN, TINTA) + '</g>')
    txt, yf = parrafo(texto, 60, yc + 46, 27, FM, TINTA, W - 120, 35)
    return ''.join(g) + txt, yf
o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
fmt = lambda v: str(v).replace('.', ',')
gc = lv[lv.fna == 'Gato Colorado'].iloc[0]
g, y = fila(yt + 60, 'A MÁS DE UNA HORA', f'{fmt(rv["pct_mas_60_solo_sf"])} %', f'{fmt(rv["pct_mas_60_con_vecinas"])} %',
            f'de la población. Son unas {round(rv["personas_mas_60_solo_sf"] - rv["personas_mas_60_con_vecinas"], -4) // 1000} mil personas menos, sobre todo cerca de los límites.'); o.append(g)
g, y = fila(y + 50, 'GATO COLORADO', hm(gc.min3).upper(), hm(gc.minv).upper(), 'Es el que más gana: le queda más cerca el hospital de Sáenz Peña, en Chaco.'); o.append(g)
g, y = fila(y + 50, 'EL NORTE SIGUE LEJOS', hm(rv['mediana_9_de_julio_solo_sf']).upper(), hm(rv['mediana_9_de_julio_con_vecinas']).upper(),
            'tarda la mitad de las localidades de 9 de Julio. Cruzar el límite ayuda, pero no alcanza.'); o.append(g)
o.append('</g>')
pv = rv['personas_por_hospital_vecino']; top3 = list(pv)[:3]
txt, yf = parrafo(f'{round(rv["personas_mas_cerca_de_otra_provincia"], -4) // 1000} mil santafesinos tienen más cerca un hospital de otra provincia, la mayoría el de San Francisco, San Nicolás o Pergamino. Atenderse ahí depende de la derivación.', 60, y + 64, 24, FR, GRIS, W - 120, 31)
o.append(txt + T('¡Gracias por la pregunta!', 60, yf + 56, 30, FM, ROJO))
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Guía sticker" style="display:none" id="guia"><rect x="190" y="1450" width="700" height="150" rx="22" fill="none" stroke="{ROJO}" stroke-width="4" stroke-dasharray="16 10"/>' + T('ACÁ VA LA ENCUESTA', 540, 1510, 26, ST, ROJO, 'middle', track=1) + T('¿Te sorprendió? · SÍ / NO', 540, 1560, 26, FM, ROJO, 'middle') + '</g>')
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Firma"><image x="{W/2-150:.0f}" y="1640" width="300" height="58" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/></g>')
print('historia 2: texto hasta', round(yf + 56))
t = '\n'.join(o) + '</svg>'
open('diseno/historia_06_5_vecinas_numeros.svg', 'w').write(t)
open('diseno/historia_06_5_vecinas_numeros_GUIA.svg', 'w').write(t.replace('style="display:none" id="guia"', 'id="guia"'))
