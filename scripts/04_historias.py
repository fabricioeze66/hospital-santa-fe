"""PARALELO SUR #06 · historias de Instagram de 1080 x 1920.
1 y 2: una sola imagen partida en dos. El mapa de la provincia empieza abajo en la primera y sigue arriba en la segunda,
así al tocar se baja de norte a sur. 3: la encuesta. La capa "GUÍA sticker" está oculta: marca dónde va el sticker."""
import sys
sys.path.insert(0, 'scripts')
from mapa_comun import *
from texto_svg import ancho
W, H = 1080, 1920
MY1 = 1060                                       # dónde empieza el mapa en la historia 1
def nueva(seed):
    o = inicio(W, H, seed)
    o[0] = o[0].replace('</defs>', f'<clipPath id="pagina"><rect width="{W}" height="{H}"/></clipPath>'
        '<filter id="sombra" x="-10%" y="-10%" width="130%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dx="5" dy="10"/>'
        '<feFlood flood-color="#000" flood-opacity="0.30"/><feComposite operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    return o
def firma(o): o.append(f'<g inkscape:groupmode="layer" inkscape:label="Firma"><image x="{W/2-150:.0f}" y="1640" width="300" height="58" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/></g>')
def cab(o, der):
    o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">' + f'<rect x="60" y="232" width="{W-120}" height="3" fill="{TINTA}"/>'
             + T('PARALELO SUR', 60, 214, 22, CP, ROJO, track=1) + T(der, W - 60, 214, 22, CP, TINTA, 'end', track=1) + '</g>')
def mapa_tira(o, y0):
    m = Mapa(0, y0, W)
    o.append(m.capas('pagina')); o.append(f'<g clip-path="url(#pagina)">{m.hospitales(17)}{rotulos(m, 25, 26, dxc=28, sin=("San Javier",))}</g>')
    # bordes de la foto: arriba en la historia 1 y abajo en la 2 (la unión entre las dos queda sin borde)
    for yy in (m.y0, m.y0 + m.h):
        if 0 < yy < H: o.append(f'<rect x="0" y="{yy - 3:.1f}" width="{W}" height="6" fill="{TINTA}"/>')
    return m

# ================= HISTORIA 1: título + norte de la provincia
o = nueva(201); cab(o, 'NUEVO MAPA · #06')
s = 124; y1 = 330 + s * 0.8; y2 = y1 + s * 0.8 + 24
o.append('<g inkscape:groupmode="layer" inkscape:label="Título"><g filter="url(#desgaste)">' + T('¿CUÁNTO FALTA', 60, y1, s, AN, TINTA) + '</g>')
w1 = ancho('PARA EL ', s, AN); w2 = ancho('HOSPITAL', s, AN)
o.append(f'<rect x="{60 + w1 - 12:.1f}" y="{y2 - s*0.8 - 12:.1f}" width="{w2 + 24:.1f}" height="{s*0.8 + 24:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('PARA EL HOSPITAL?', 60, y2, s, AN, TINTA) + '</g>')
txt, yst = parrafo('Tiempo en auto hasta el hospital público de alta complejidad más cercano, de norte a sur.', 60, y2 + 64, 30, FM, TINTA, W - 120, 39)
o.append(txt + '</g>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
ly = yst + 90
for i, (c, t) in enumerate(CLASES):
    x = 60 + (i % 3) * 330; y = ly + (i // 3) * 46
    o.append(f'<rect x="{x}" y="{y - 13}" width="44" height="11" fill="{c}"/>' + T(t, x + 58, y, 25, FM, TINTA))
x = 60 + 2 * 330; y = ly + 46
o.append(cruz(x + 16, y - 9, 15) + T('hospital', x + 58, y, 25, FM, TINTA) + '</g>')
m = mapa_tira(o, MY1)
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Seguí"><rect x="{W-330}" y="{H-92}" width="290" height="58" fill="{TINTA}"/>'
         + T('TOCÁ Y BAJÁ', W - 315, H - 52, 26, ST, AMA, track=1) + f'<path d="M{W-78},{H-72} v26 m-10,-10 l10,10 l10,-10" fill="none" stroke="{AMA}" stroke-width="4"/></g>')
print('historia 1: leyenda hasta', round(ly + 46), '· mapa desde', MY1, '· alto del mapa', round(m.h))
open('diseno/historia_06_1_norte.svg', 'w').write('\n'.join(o) + '</svg>')

# ================= HISTORIA 2: sur de la provincia + dato
o = nueva(202)
m = mapa_tira(o, MY1 - H)
yb = m.y0 + m.h                                  # dónde termina el mapa
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Dato">')
y = yb + 70; mil = int(round(res['personas_mas_60_tercer'] / 1000, -1))
o.append(f'<rect x="60" y="{y}" width="{W-120}" height="5" fill="{TINTA}"/>' + T('A MÁS DE UNA HORA', 60, y + 46, 30, ST, TINTA, track=1))
sc = 150; yc = y + 80 + sc * 0.8; wc = ancho(f'{mil} MIL', sc, AN)
o.append(f'<rect x="52" y="{yc - sc*0.8 - 10:.1f}" width="{wc + 18:.1f}" height="{sc*0.8 + 20:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste_suave)">' + T(f'{mil} MIL', 60, yc, sc, AN, TINTA) + '</g>')
txt, yf = parrafo(f'personas, el {str(res["pct_mas_60_tercer"]).replace(".", ",")} % de la provincia, viven a más de 1 hora de un hospital de alta complejidad. En el norte, a más de 3 horas.', 60, yc + 64, 32, FM, TINTA, W - 120, 41)
o.append(txt + T('El mapa completo y los números, en el feed.', 60, yf + 76, 28, FM, ROJO) + '</g>')
firma(o)
print('historia 2: mapa hasta', round(yb), '· texto hasta', round(yf + 76))
open('diseno/historia_06_2_sur.svg', 'w').write('\n'.join(o) + '</svg>')

# ================= HISTORIA 3: encuesta
o = nueva(203); cab(o, 'PARALELO SUR #06')
s = 120; y1 = 270 + s * 0.8; y2 = y1 + s * 0.8 + 22
o.append('<g inkscape:groupmode="layer" inkscape:label="Título"><g filter="url(#desgaste)">' + T('¿Y VOS,', 60, y1, s, AN, TINTA) + '</g>')
w = ancho('CUÁNTO', s, AN)
o.append(f'<rect x="48" y="{y2 - s*0.8 - 12:.1f}" width="{w + 24:.1f}" height="{s*0.8 + 24:.1f}" fill="{AMA}" filter="url(#desgaste_suave)"/>')
o.append('<g filter="url(#desgaste)">' + T('CUÁNTO TARDÁS?', 60, y2, s, AN, TINTA) + '</g>')
o.append(T('Desde tu casa hasta el hospital de alta complejidad más cercano.', 60, y2 + 58, 28, FM, TINTA) + '</g>')
# tarjeta con el norte ampliado, recortada con clipPath
cx0, cy0, cw, ch = 110, y2 + 110, 860, 560
o[0] = o[0].replace('</defs>', f'<clipPath id="tarjeta"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}"/></clipPath></defs>')
esc = 1.3                                                          # el mapa a 1,6 veces el ancho de la página
mz = Mapa(0, 0, W * esc); gx, gy = mz.G(-61.30, -28.58)            # centro de la tarjeta: 9 de Julio
mz = Mapa(cx0 + cw / 2 - gx, cy0 + ch / 2 - gy, W * esc)
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Mapa ampliado"><g transform="rotate(-1.5 {cx0+cw/2} {cy0+ch/2})"><g filter="url(#sombra)"><rect x="{cx0-14}" y="{cy0-14}" width="{cw+28}" height="{ch+28}" fill="{CARTA}" stroke="{TINTA}" stroke-width="3"/></g>')
o.append(f'<g clip-path="url(#tarjeta)"><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="{PAPEL}"/>{mz.capas()}')
for n in ('Gato Colorado', 'Villa Minetti', 'Tostado', 'Santa Margarita'):
    q = loc[loc.fna == n].geometry.iloc[0]; x, y = mz.G(q.x, q.y)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{TINTA}" stroke="{PAPEL}" stroke-width="2"/>' + T(n, x + 14, y - 2, 26, FM, TINTA, halo=PAPEL) + T(hm(tiempo(n)), x + 14, y + 28, 26, FM, ROJO, halo=PAPEL))
o.append(f'</g><rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" fill="none" stroke="{TINTA}" stroke-width="3"/>')
o.append(f'<rect x="{cx0 + 20}" y="{cy0 + 20}" width="250" height="44" fill="{TINTA}"/>' + T('9 DE JULIO', cx0 + 36, cy0 + 52, 26, ST, AMA, track=1) + '</g></g>')
qy = cy0 + ch + 80; sh = 190
o.append(f'<g inkscape:groupmode="layer" inkscape:label="GUÍA sticker (ocultar)" style="display:none" id="guia">'
         f'<rect x="190" y="{qy}" width="700" height="{sh}" rx="28" fill="#2F7DE1" fill-opacity="0.12" stroke="#2F7DE1" stroke-width="4" stroke-dasharray="16 10"/>'
         + T('ENCUESTA: MENOS DE 1 H / MÁS DE 1 H', W / 2, qy + sh / 2 + 12, 28, CP, '#2F7DE1', 'middle') + '</g>')
o.append(T('VOTÁ', 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1) + T('VOTÁ', W - 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1))
firma(o)
print('historia 3: tarjeta', round(cy0), '-', round(cy0 + ch), '· encuesta', round(qy), '-', round(qy + sh))
svg = '\n'.join(o) + '</svg>'
open('diseno/historia_06_3_encuesta.svg', 'w').write(svg)
open('diseno/historia_06_3_encuesta_GUIA.svg', 'w').write(svg.replace('style="display:none" id="guia"', 'id="guia"'))
