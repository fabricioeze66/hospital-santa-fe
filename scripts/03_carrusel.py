"""PARALELO SUR #06 · ¿Cuánto falta para el hospital? · carrusel de Instagram en tres placas de 1080 x 1350.
Placa 1: el mapa. Placa 2: los números. Placa 3: las localidades más lejos y cómo se calculó. SVG con capas para Inkscape."""
import sys
sys.path.insert(0, 'scripts')
from mapa_comun import *
from texto_svg import ancho
W, H, N = 1080, 1350, 3
def cabecera(o, kicker, n):
    o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">' + T(kicker, 42, 60, 19, CP, TINTA, track=0.5))
    o.append(f'<image x="{W-40-250}" y="30" width="250" height="48" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/>')
    o.append(T(f'{n}/{N}', W - 42, 1322, 19, CP, TINTA, 'end', track=1) + '</g>')
def titulo(o, partes, s, y0=104, x0=40):
    yt = y0 + s * 0.80; x = x0
    o.append('<g inkscape:groupmode="layer" inkscape:label="Título">')
    for t, r in partes:
        w = ancho(t, s, AN)
        if r: o.append(f'<rect x="{x - 10:.1f}" y="{yt - s*0.80 - 8:.1f}" width="{w + 20:.1f}" height="{s*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
        x += w
    o.append('<g filter="url(#desgaste)">' + T(''.join(p for p, _ in partes), x0, yt, s, AN, TINTA) + '</g></g>')
    return yt
def sigue(o, txt, y=1322):
    o.append(T(txt, 40, y, 19, FM, TINTA) + f'<path d="M{40 + ancho(txt, 19, FM) + 14:.1f},{y-6} h34 m-12,-9 l12,9 l-12,9" fill="none" stroke="{TINTA}" stroke-width="3"/>')

# ============================================================ PLACA 1: EL MAPA
o = inicio(W, H, 61)
cabecera(o, 'PARALELO SUR #06  ·  PROVINCIA DE SANTA FE  ·  INFORME SOCIAL', 1)
yt = titulo(o, [('¿CUÁNTO FALTA PARA ', False)], s=62, y0=98)
yt2 = titulo(o, [('EL ', False), ('HOSPITAL', True), ('?', False)], s=62, y0=yt + 14)
MH = 1290 - (yt2 + 30); m = Mapa(26, yt2 + 30, MH * E['w'] / E['h'])
o.append(m.capas()); o.append(m.hospitales(12)); o.append(rotulos(m, 17, 19))
cx = 640
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
o.append(T('TIEMPO EN AUTO HASTA', cx, yt2 + 92, 19, CP, TINTA) + T('EL MÁS CERCANO', cx, yt2 + 116, 19, CP, TINTA))
g, yl = leyenda(cx, yt2 + 160, 21, 38); o.append(g)
txt, yf = parrafo('Por la red de rutas y caminos, a la velocidad de cada tipo de camino y sin tránsito.', cx, yl + 52, 20, FR, GRIS, 400, 26)
o.append(txt + '</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Dato">')
yd = yf + 90
o.append(f'<rect x="{cx}" y="{yd}" width="400" height="5" fill="{TINTA}"/>' + T('EL NORTE, EN NEGRO', cx, yd + 40, 24, ST, TINTA, track=1))
txt, yf2 = parrafo(f'En el departamento 9 de Julio, la mitad de las localidades queda a más de {res["deptos_mediana_min_tercer"]["9 de Julio"] // 60} horas del hospital de alta complejidad más cercano.', cx, yd + 80, 22, FM, TINTA, 400, 29)
o.append(txt)
yd = yf2 + 70
o.append(f'<rect x="{cx}" y="{yd}" width="400" height="5" fill="{TINTA}"/>' + T('SOLO 5 CIUDADES', cx, yd + 40, 24, ST, TINTA, track=1))
txt, yf2 = parrafo('Los 11 hospitales de alta complejidad están en Rosario, Santa Fe, Rafaela, Reconquista y Venado Tuerto.', cx, yd + 80, 22, FM, TINTA, 400, 29)
o.append(txt + '</g>')
sigue(o, 'Los números, en la siguiente')
o.append('</svg>')
open('diseno/paralelosur_06_1_mapa.svg', 'w').write('\n'.join(o))
print('placa 1: mapa', round(m.x0), round(m.y0), round(m.w), round(m.h), '· columna hasta', round(yf2))

# ============================================================ PLACA 2: LOS NÚMEROS
o = inicio(W, H, 73)
cabecera(o, 'PARALELO SUR #06  ·  ¿CUÁNTO FALTA PARA EL HOSPITAL?', 2)
yt = titulo(o, [('LOS NÚMEROS', False)], s=96)
txt, y = parrafo(f'En Santa Fe hay {res["hospitales_tercer_nivel"]} hospitales públicos de alta complejidad, en solo 5 ciudades. Así se reparte la población según cuánto tarda en llegar al más cercano:', 40, yt + 50, 26, FM, TINTA, 1000, 33)
o.append(txt)
o.append('<g inkscape:groupmode="layer" inkscape:label="Barra">')
yb = y + 30; hb = 50; x = 40; pc = list(res['por_clase_tercer_nivel'].values())
etiq = ['menos de 30 min', '30 a 60', '1 a 1:30', '1:30 a 2', '+2 h']
for (c, _), v, e in zip(CLASES, pc, etiq):
    w = v / 100 * 1000
    o.append(f'<rect x="{x:.1f}" y="{yb}" width="{w:.1f}" height="{hb}" fill="{c}" stroke="{TINTA}" stroke-width="2.5"/>')
    if w > 70: o.append(T(f'{round(v)} %', x + w / 2, yb + 35, 24, CP, TINTA if c in ('#F2B705', '#E8861A') else CARTA, 'middle'))
    x += w
x = 40
for (c, _), v, e in zip(CLASES[:2], pc[:2], ['menos de 30 min', '30 min a 1 h']):
    w = v / 100 * 1000; o.append(T(e, x + w / 2, yb + hb + 30, 19, FM, TINTA, 'middle')); x += w
o.append(T(f'más de 1 h: {str(res["pct_mas_60_tercer"]).replace(".", ",")} %', 1040, yb + hb + 30, 19, FM, ROJO, 'end'))
o.append('</g>')
def bloque(y, rotulo, cifra, texto, color, resalte, sc=112):
    g = [f'<rect x="40" y="{y}" width="1000" height="5" fill="{TINTA}"/>']
    if color: g.append(f'<rect x="40" y="{y + 20}" width="30" height="12" fill="{color}"/>')
    g.append(T(rotulo, 82 if color else 40, y + 37, 24, ST, TINTA, track=1))
    yc = y + 54 + sc * 0.80
    if resalte:
        wc = ancho(cifra, sc, AN)
        g.append(f'<rect x="34" y="{yc - sc*0.80 - 8:.1f}" width="{wc + 16:.1f}" height="{sc*0.80 + 16:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
    g.append('<g filter="url(#desgaste_suave)">' + T(cifra, 40, yc, sc, AN, TINTA) + '</g>')
    xt = 40 + ancho(cifra, sc, AN) + 36
    txt, yf = parrafo(texto, xt, yc - sc * 0.80 + 26, 27, FM, TINTA, 1040 - xt, 35)
    return ''.join(g) + txt, max(yc, yf)
o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
y = yb + hb + 70
mil = round(res['personas_mas_60_tercer'] / 1000, -1)
g, y = bloque(y, 'A MÁS DE UNA HORA', f'{int(mil)} MIL', f'personas, el {str(res["pct_mas_60_tercer"]).replace(".", ",")} % de la provincia, viven a más de 1 hora en auto de un hospital de alta complejidad.', CLASES[2][0], True); o.append(g)
g, y = bloque(y + 38, 'EL MÁS LEJOS', hm(res['max_min_tercer']).upper(), f'tarda Gato Colorado, en el límite con Chaco, en llegar al hospital de Reconquista.', CLASES[4][0], False); o.append(g)
dm = res['deptos_mediana_min_tercer']
g, y = bloque(y + 38, 'DE PUNTA A PUNTA', hm(dm['Rosario']).upper(), f'tarda en llegar la mitad de las localidades del departamento Rosario. En 9 de Julio, {hm(dm["9 de Julio"])}.', CLASES[0][0], False); o.append(g)
g, y = bloque(y + 38, 'EL HOSPITAL SÍ ESTÁ CERCA', f'{str(round(100 - res["pct_mas_60_cualquiera"], 1)).replace(".", ",")} %', 'llega en menos de 1 hora a algún hospital con internación. Lo que queda lejos es la alta complejidad.', None, False); o.append(g)
o.append('</g>')
txt, _ = parrafo('Población estimada por hexágonos de 400 m. Tiempo en auto particular, sin tránsito ni derivaciones.', 40, 1262, 19, FR, GRIS, 1000, 25)
o.append(txt); sigue(o, 'Las más lejos y cómo se calculó')
o.append('</svg>')
open('diseno/paralelosur_06_2_numeros.svg', 'w').write('\n'.join(o))
print('placa 2: cifras hasta', round(y))

# ============================================================ PLACA 3: LAS MÁS LEJOS Y EL MÉTODO
o = inicio(W, H, 89)
cabecera(o, 'PARALELO SUR #06  ·  ¿CUÁNTO FALTA PARA EL HOSPITAL?', 3)
yt = titulo(o, [('LAS MÁS ', False), ('LEJOS', True)], s=96)
o.append(T('Localidades con más tiempo hasta el hospital de alta complejidad más cercano.', 40, yt + 50, 24, FM, TINTA))
o.append('<g inkscape:groupmode="layer" inkscape:label="Ranking">')
top = loc.sort_values('min3', ascending=False).head(8); y0 = yt + 104; mx = top.min3.max()
for k, (_, r) in enumerate(top.iterrows()):
    y = y0 + k * 56; w = r.min3 / mx * 470
    o.append(T(r.fna, 40, y + 26, 24, FM, TINTA) + T(r.nom_depto, 40 + ancho(r.fna, 24, FM) + 12, y + 26, 19, FR, GRIS))
    o.append(f'<rect x="530" y="{y + 6}" width="{w:.1f}" height="26" fill="{TINTA}"/>' + T(hm(r.min3), 530 + w - 10, y + 27, 21, CP, CARTA, 'end'))
o.append('</g>')
y = y0 + 8 * 56 + 30
o.append('<g inkscape:groupmode="layer" inkscape:label="Método">')
o.append(f'<rect x="40" y="{y}" width="1000" height="5" fill="{TINTA}"/>' + T('CÓMO SE CALCULÓ', 40, y + 42, 26, ST, TINTA, track=1))
items = [('Hospitales', 'los de tercer nivel del Ministerio de Salud de Santa Fe, que son los de alta complejidad. Incluye 3 pediátricos.'),
         ('Recorrido', 'por rutas nacionales, provinciales y caminos rurales del IGN, hasta el hospital más rápido.'),
         ('Velocidades', 'asfalto 80 a 90 km/h, ripio 50 y tierra 35. Sin tránsito y con los caminos secos.'),
         ('No incluye', 'sanatorios privados, hospitales de otras provincias ni traslados en ambulancia o avión sanitario.')]
yy = y + 88
for t, d in items:
    o.append(hexa(56, yy - 8, 12, AMA) + T(t, 80, yy, 23, FM, TINTA))
    txt, yy = parrafo(d, 80, yy + 29, 21, FR, TINTA, 960, 27); o.append(txt); yy += 44
o.append('</g>')
txt, ye = parrafo('Fuentes: Ministerio de Salud de Santa Fe, efectores por nivel de atención (2025), vía IDESF · Red vial y localidades: IGN · Población: Kontur Population (dic. 2026) · Mapa: QGIS. Diseño: Inkscape.', 40, 1252, 18, FR, GRIS, 1000, 23)
o.append(txt + '</svg>')
open('diseno/paralelosur_06_3_lejos.svg', 'w').write('\n'.join(o))
print('placa 3: método hasta', round(yy), '· fuentes', 1252, '-', round(ye))
