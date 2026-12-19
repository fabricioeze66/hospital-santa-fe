"""Piezas comunes del diseño de Paralelo Sur: colores, fuentes, texto en trazos, papel y cabecera."""
import base64
from texto_svg import texto_trazo, ancho, filtros
TINTA = '#141414'; PAPEL = '#EDE6D6'; AMA = '#F2B705'; ROJO = '#D7262E'; GRAF = '#8A847A'; GRIS = '#6E685F'; CARTA = '#F7F2E7'
AN = 'Anton-Regular.ttf'; FR = 'FiraSans-Regular.ttf'; FM = 'FiraSans-Medium.ttf'; CP = 'CourierPrime-Bold.ttf'; ST = 'SairaStencilOne-Regular.ttf'
def b64(f): return 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
def miles(v): return f'{v:,.0f}'.replace(',', '.')
def T(t, x, y, s, f, fill, anchor='start', track=0, halo=None, rot=None):
    w = ancho(t, s, f, track)
    x0 = x - w / 2 if anchor == 'middle' else (x - w if anchor == 'end' else x)
    d, _ = texto_trazo(t, x0, y, s, f, track)
    h = f'<path d="{d}" fill="none" stroke="{halo}" stroke-width="{s*0.34:.1f}" stroke-linejoin="round" opacity="0.92"/>' if halo else ''
    g = h + f'<path d="{d}" fill="{fill}"/>'
    return f'<g transform="rotate({rot:.1f} {x:.1f} {y:.1f})">{g}</g>' if rot is not None else g
def lineas(t, s, f, wmax):
    out, cur = [], ''
    for p in t.split():
        q = (cur + ' ' + p).strip()
        if ancho(q, s, f) <= wmax: cur = q
        else: out.append(cur); cur = p
    return out + [cur]
def parrafo(t, x, y, s, f, fill, wmax, lh):
    ls = lineas(t, s, f, wmax)
    return ''.join(T(l, x, y + i * lh, s, f, fill) for i, l in enumerate(ls)), y + (len(ls) - 1) * lh
def inicio(W, H, seed):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{filtros(seed)}</defs>',
            f'<g inkscape:groupmode="layer" inkscape:label="Papel"><rect width="{W}" height="{H}" fill="{PAPEL}"/><rect width="{W}" height="{H}" filter="url(#manchado)" opacity="0.5"/><rect width="{W}" height="{H}" filter="url(#papel)" opacity="0.55"/></g>']
def caja(x, y, w, h):
    return (f'<rect x="{x+6}" y="{y+6}" width="{w}" height="{h}" fill="{TINTA}" opacity="0.85"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CARTA}" stroke="{TINTA}" stroke-width="3"/>')
def hexa(cx, cy, r, fill, stroke=TINTA, sw=2):
    import math
    p = ' '.join(f'{cx + r*math.cos(math.radians(60*k+30)):.1f},{cy + r*math.sin(math.radians(60*k+30)):.1f}' for k in range(6))
    return f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
