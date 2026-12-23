"""PARALELO SUR #06 · historia para mejores amigos: ¿es un montón la canción que le puse al posteo? Con lugar para encuesta."""
import sys, math
sys.path.insert(0, 'scripts')
from mapa_comun import *
from texto_svg import ancho
W, H = 1080, 1920
o = inicio(W, H, 307)
o[0] = o[0].replace('</defs>', '<filter id="sombra" x="-10%" y="-10%" width="130%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dx="5" dy="10"/>'
                    '<feFlood flood-color="#000" flood-opacity="0.30"/><feComposite operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
o.append('<g inkscape:groupmode="layer" inkscape:label="Cabecera">' + f'<rect x="60" y="232" width="{W-120}" height="3" fill="{TINTA}"/>'
         + T('PARALELO SUR', 60, 214, 22, CP, ROJO, track=1) + T('CONSULTA URGENTE', W - 60, 214, 22, CP, TINTA, 'end', track=1) + '</g>')
# título
s = 132; y1 = 268 + s * 0.8; y2 = y1 + s * 0.8 + 24
o.append('<g inkscape:groupmode="layer" inkscape:label="Título"><g filter="url(#desgaste)">' + T('¿ES UN', 60, y1, s, AN, TINTA) + '</g>')
w = ancho('MONTÓN?', s, AN)
o.append(f'<rect x="46" y="{y2 - s*0.8 - 14:.1f}" width="{w + 28:.1f}" height="{s*0.8 + 28:.1f}" fill="{AMA}" filter="url(#desgaste_suave)" transform="rotate(-1.5 {60 + w/2:.0f} {y2 - s*0.4:.0f})"/>')
o.append('<g filter="url(#desgaste)">' + T('MONTÓN?', 60, y2, s, AN, TINTA) + '</g>')
txt, yt = parrafo('Al mapa de los hospitales le puse de fondo:', 60, y2 + 70, 32, FM, TINTA, W - 120, 41)
o.append(txt + '</g>')
# tarjeta de "sonando ahora", genérica
cy = yt + 34; cx0, cw, ch = 90, 900, 190
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Canción"><g transform="rotate(1.2 {cx0+cw/2} {cy+ch/2})"><g filter="url(#sombra)"><rect x="{cx0}" y="{cy}" width="{cw}" height="{ch}" fill="{TINTA}"/></g>')
# casete simplificado
kx, ky = cx0 + 34, cy + 36
o.append(f'<rect x="{kx}" y="{ky}" width="190" height="118" rx="10" fill="{AMA}"/><rect x="{kx+22}" y="{ky+22}" width="146" height="46" rx="6" fill="{TINTA}"/>'
         + ''.join(f'<circle cx="{kx+60+i*70}" cy="{ky+45}" r="15" fill="{AMA}"/><circle cx="{kx+60+i*70}" cy="{ky+45}" r="6" fill="{TINTA}"/>' for i in range(2))
         + f'<path d="M{kx+40},{ky+118} l14,-24 h82 l14,24 z" fill="{TINTA}"/>')
o.append(T('SONANDO DE FONDO', cx0 + 260, cy + 62, 22, CP, AMA, track=1))
o.append(T('Ven y sana mi dolor', cx0 + 260, cy + 112, 46, AN, CARTA))
# barra de reproducción
o.append(f'<rect x="{cx0+260}" y="{cy+140}" width="590" height="6" fill="{GRIS}"/><rect x="{cx0+260}" y="{cy+140}" width="430" height="6" fill="{ROJO}"/><circle cx="{cx0+690}" cy="{cy+143}" r="10" fill="{ROJO}"/>')
o.append('</g></g>')
# el montón-ómetro
gy = cy + ch + 104; gx = W / 2; R = 250
o.append('<g inkscape:groupmode="layer" inkscape:label="Montonómetro">')
o.append(T('MONTONÓMETRO', gx, gy - 14, 30, ST, TINTA, 'middle', track=2))
cols = ['#F2B705', '#E8861A', '#D7262E', '#8E1B22', '#141414']
for i, c in enumerate(cols):
    a0 = math.pi * (1 - i / 5); a1 = math.pi * (1 - (i + 1) / 5)
    p = lambda a, r: (gx + r * math.cos(a), gy + 40 + R - r * math.sin(a) - R + R)
    x0, y0 = gx + R * math.cos(a0), gy + 40 + R - R * math.sin(a0); x1, y1_ = gx + R * math.cos(a1), gy + 40 + R - R * math.sin(a1)
    r2 = R - 62
    x2, y2_ = gx + r2 * math.cos(a1), gy + 40 + R - r2 * math.sin(a1); x3, y3 = gx + r2 * math.cos(a0), gy + 40 + R - r2 * math.sin(a0)
    o.append(f'<path d="M{x0:.1f},{y0:.1f} A{R},{R} 0 0 1 {x1:.1f},{y1_:.1f} L{x2:.1f},{y2_:.1f} A{r2},{r2} 0 0 0 {x3:.1f},{y3:.1f} Z" fill="{c}" stroke="{PAPEL}" stroke-width="4"/>')
base = gy + 40 + R
o.append(T('sutil', gx - R + 35, base + 44, 28, FM, TINTA, 'middle') + T('un montón', gx + R - 50, base + 44, 28, FM, TINTA, 'middle'))
an = math.radians(14)                                         # la aguja, casi al fondo
nx, ny = gx + (R - 40) * math.cos(an), base - (R - 40) * math.sin(an)
o.append(f'<path d="M{gx - 12 * math.sin(an):.1f},{base - 12 * math.cos(an):.1f} L{nx:.1f},{ny:.1f} L{gx + 12 * math.sin(an):.1f},{base + 12 * math.cos(an):.1f} Z" fill="{TINTA}"/>'
         f'<circle cx="{gx}" cy="{base}" r="26" fill="{TINTA}"/><circle cx="{gx}" cy="{base}" r="10" fill="{AMA}"/>')
o.append(cruz(gx, base - 104, 30))
o.append('</g>')
# encuesta
qy = base + 128; sh = 180
o.append(f'<g inkscape:groupmode="layer" inkscape:label="GUÍA sticker (ocultar)" style="display:none" id="guia">'
         f'<rect x="190" y="{qy}" width="700" height="{sh}" rx="28" fill="#2F7DE1" fill-opacity="0.12" stroke="#2F7DE1" stroke-width="4" stroke-dasharray="16 10"/>'
         + T('ENCUESTA: ES UN MONTÓN / ES PERFECTA', W / 2, qy + sh / 2 + 12, 28, CP, '#2F7DE1', 'middle') + '</g>')
o.append(T('VOTÁ', 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1) + T('VOTÁ', W - 110, qy + sh / 2 + 10, 24, CP, ROJO, 'middle', track=1))
o.append(T('Sean sinceros, pero no tanto.', W / 2, base + 92, 26, FM, GRIS, 'middle'))
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Firma"><image x="{W/2-150:.0f}" y="1640" width="300" height="58" xlink:href="{b64("identidad/paralelosur_firma_oscura.png")}"/></g>')
print('título hasta', round(yt), '· canción', round(cy), '-', round(cy + ch), '· medidor', round(gy), '-', round(base + 44), '· encuesta', round(qy), '-', round(qy + sh), '· pie', round(base + 92))
svg = '\n'.join(o) + '</svg>'
open('diseno/historia_06_cancion.svg', 'w').write(svg)
open('diseno/historia_06_cancion_GUIA.svg', 'w').write(svg.replace('style="display:none" id="guia"', 'id="guia"'))
