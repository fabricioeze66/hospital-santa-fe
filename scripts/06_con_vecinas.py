"""PARALELO SUR #06 · seguimiento: ¿y si se suman los hospitales de las provincias vecinas?
Mismo cálculo que 01_tiempos.py, con rutas nacionales y provinciales de toda la región y 8 hospitales públicos de referencia
de Entre Ríos, Chaco, Corrientes, Córdoba y Buenos Aires (datos/hospitales_vecinas.csv).

Texto original:
Tiempo por ruta desde cada lugar de la provincia de Santa Fe hasta el hospital público de alta complejidad
(tercer nivel) más cercano, y hasta cualquier hospital con internación (segundo o tercer nivel).
Red vial del IGN (nacional, provincial y terciaria) armada como grafo; velocidades supuestas por tipo de camino."""
import sys, json
import numpy as np, pandas as pd, geopandas as gpd, networkx as nx
from scipy.spatial import cKDTree
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw'
RAW2 = sys.argv[3] if len(sys.argv) > 3 else '../raw2'
KONTUR = sys.argv[2] if len(sys.argv) > 2 else '../raw/kontur.gpkg'
CRS = 5347
# velocidades en km/h: asfalto nacional 90, asfalto provincial 80, ripio 50, tierra 35, caminos terciarios asfaltados 60
def velocidad(fuente, rst):
    if fuente == 'nacional': return 90 if rst == 1 else 40
    if fuente == 'provincial': return {1: 80, 2: 50}.get(rst, 40)
    return 60 if rst == 1 else 35
VACC = 30                                  # tramo final hasta la ruta, en línea recta, a 30 km/h

prov = gpd.read_file(f'{RAW}/provincia.json').to_crs(CRS)
sf = prov[prov.fna == 'Provincia de Santa Fe'].geometry.iloc[0]
zona = sf.buffer(40000)                    # rutas hasta 40 km afuera, por si un camino sale y vuelve a entrar
partes = []
from shapely.geometry import box
region = gpd.GeoSeries([box(-63.8, -35.1, -58.0, -26.2)], crs=4326).to_crs(CRS).iloc[0]
for f in ('nacional', 'provincial', 'terciaria'):
    if f == 'terciaria': g = gpd.read_file(f'{RAW}/vial_{f}.json').to_crs(CRS)[['rst', 'geometry']]; g = g[g.intersects(zona)]
    else: g = gpd.read_file(f'{RAW2}/vial_{f}.json').to_crs(CRS)[['rst', 'geometry']]; g = g[g.intersects(region)]
    g = g.explode(index_parts=False); g['fuente'] = f; partes.append(g)
vias = gpd.GeoDataFrame(pd.concat(partes, ignore_index=True), crs=CRS)
vias['kmh'] = [velocidad(f, r) for f, r in zip(vias.fuente, vias.rst)]
# nodar la red: cortar todas las líneas donde se cruzan, para que un camino de tierra que cruza una ruta quede conectado
import shapely
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
# antes, unir cada punta suelta con la línea más cercana a menos de 150 m (cruces y empalmes mal digitalizados)
arbol_l = shapely.STRtree(vias.geometry.values); puntas = {}
for g in vias.geometry.values:
    for c in (g.coords[0], g.coords[-1]):
        k = (round(c[0]), round(c[1])); puntas[k] = puntas.get(k, 0) + 1
conect = []
for (x, y), n in puntas.items():
    if n > 1: continue
    p = Point(x, y)
    for j in arbol_l.query(p.buffer(150)):
        g = vias.geometry.values[j]
        if g.distance(p) < 1e-6 or g.distance(p) > 150: continue
        q = nearest_points(p, g)[1]
        if p.distance(q) > 1: conect.append((p.distance(q), LineString([p, q])))
conect = [l for _, l in sorted(conect, key=lambda t: t[0])]
con = gpd.GeoDataFrame({'rst': 9, 'fuente': 'conector', 'kmh': VACC}, index=range(len(conect)), geometry=conect, crs=CRS)
print('conectores agregados:', len(con))
vias = gpd.GeoDataFrame(pd.concat([vias, con], ignore_index=True), crs=CRS)
cortadas = gpd.GeoDataFrame(geometry=list(shapely.unary_union(vias.geometry.values).geoms), crs=CRS)
medio = cortadas.geometry.interpolate(0.5, normalized=True)
idx = gpd.GeoDataFrame(geometry=medio, crs=CRS).sjoin_nearest(vias[['kmh', 'fuente', 'rst', 'geometry']], how='left', max_distance=2)
idx = idx[~idx.index.duplicated(keep='first')]
cortadas['kmh'] = idx.kmh.values; cortadas['fuente'] = idx.fuente.values; cortadas['rst'] = idx.rst.values
vias = cortadas.dropna(subset=['kmh'])

# grafo: cada vértice redondeado a 10 m es un nodo, así se unen los tramos que se cruzan
G = nx.Graph(); clave = lambda x, y: (round(x / 10), round(y / 10))
for geom, kmh in zip(vias.geometry, vias.kmh):
    c = np.asarray(geom.coords)
    for (x1, y1), (x2, y2) in zip(c[:-1], c[1:]):
        a, b = clave(x1, y1), clave(x2, y2)
        if a == b: continue
        m = np.hypot(x2 - x1, y2 - y1) / 1000 / kmh * 60
        if not G.has_edge(a, b) or G[a][b]['min'] > m: G.add_edge(a, b, min=m)
# unir puntas sueltas a menos de 60 m (errores de digitalización)
nodos = np.array(list(G.nodes)); xy = nodos * 10.0; arbol = cKDTree(xy)
sueltos = [i for i, n in enumerate(map(tuple, nodos)) if G.degree(n) == 1]
for i in sueltos:
    for j in arbol.query_ball_point(xy[i], 60):
        if j != i and not G.has_edge(tuple(nodos[i]), tuple(nodos[j])):
            G.add_edge(tuple(nodos[i]), tuple(nodos[j]), min=np.hypot(*(xy[i] - xy[j])) / 1000 / VACC * 60)
comp = max(nx.connected_components(G), key=len); G = G.subgraph(comp).copy()
nodos = np.array(list(G.nodes)); xy = nodos * 10.0; arbol = cKDTree(xy)
print('red:', len(vias), 'tramos ·', G.number_of_nodes(), 'nodos')

hosp = pd.read_csv('datos/hospitales.csv')
vec = pd.read_csv('datos/hospitales_vecinas.csv'); vec['nivel'] = 'vecina'
hosp = pd.concat([hosp, vec], ignore_index=True)
hosp = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.lon, hosp.lat), crs=4326).to_crs(CRS)
def tiempos(fuentes):
    d, i = arbol.query(np.c_[fuentes.geometry.x, fuentes.geometry.y])
    G.add_node('S')
    for dd, ii in zip(d, i):
        n = tuple(nodos[ii]); m = dd / 1000 / VACC * 60
        if not G.has_edge('S', n) or G['S'][n]['min'] > m: G.add_edge('S', n, min=m)
    t = nx.single_source_dijkstra_path_length(G, 'S', weight='min'); G.remove_node('S')
    return np.array([t.get(tuple(n), np.inf) for n in nodos])
t3 = tiempos(hosp[hosp.nivel == 'III']); t23 = tv = tiempos(hosp[hosp.nivel.isin(['III', 'vecina'])])
tvec = tiempos(hosp[hosp.nivel == 'vecina'])
d_ = nx.multi_source_dijkstra_path_length
def en(puntos, t):
    d, i = arbol.query(np.c_[puntos.x, puntos.y]); return t[i] + d / 1000 / VACC * 60, d

# tramos, localidades y hexágonos: tiempo solo con Santa Fe (min3) y sumando las vecinas (minv)
vias = vias[(vias.fuente != 'conector') & vias.intersects(sf)].copy(); vias['geometry'] = vias.intersection(sf)
vias = vias[~vias.is_empty & vias.geom_type.isin(['LineString', 'MultiLineString'])]
mid = vias.geometry.interpolate(0.5, normalized=True)
vias['min3'] = en(mid, t3)[0].round(1); vias['minv'] = en(mid, tv)[0].round(1)
loc = gpd.read_file(f'{RAW}/localidad_bahra.json'); loc = loc[loc.nom_pcia == 'Santa Fe'].to_crs(CRS); loc['geometry'] = loc.geometry.centroid
loc['min3'] = en(loc.geometry, t3)[0].round(); loc['minv'] = en(loc.geometry, tv)[0].round(); loc['min_vec'] = en(loc.geometry, tvec)[0].round()
loc['ahorro'] = loc.min3 - loc.minv
hx = gpd.read_file(KONTUR, bbox=tuple(gpd.GeoSeries([sf], crs=CRS).to_crs(3857).total_bounds)).to_crs(CRS)
c = hx.representative_point(); hx = hx[c.within(sf)].copy(); hx = hx[hx.population > 0]
p = hx.representative_point(); hx['min3'] = en(p, t3)[0]; hx['minv'] = en(p, tv)[0]; hx['min_vec'] = en(p, tvec)[0]
pob = hx.population.sum()
def pct(col, lim): return round(float(hx.loc[hx[col] > lim, 'population'].sum() / pob * 100), 1)
def per(col, lim): return int(round(hx.loc[hx[col] > lim, 'population'].sum(), -3))
gana = hx.min_vec < hx.min3                     # zonas donde un hospital de otra provincia queda más cerca
res = {'pct_mas_60_solo_sf': pct('min3', 60), 'pct_mas_60_con_vecinas': pct('minv', 60),
       'personas_mas_60_solo_sf': per('min3', 60), 'personas_mas_60_con_vecinas': per('minv', 60),
       'pct_mas_120_solo_sf': pct('min3', 120), 'pct_mas_120_con_vecinas': pct('minv', 120),
       'pct_poblacion_mas_cerca_de_otra_provincia': round(float(hx.loc[gana, 'population'].sum() / pob * 100), 1),
       'personas_mas_cerca_de_otra_provincia': int(round(hx.loc[gana, 'population'].sum(), -3)),
       'localidades_mas_cerca_de_otra_provincia': int((loc.min_vec < loc.min3).sum()),
       'mas_ahorro': loc.sort_values('ahorro', ascending=False)[['fna', 'nom_depto', 'min3', 'minv']].head(10).to_dict('records'),
       'mas_lejanas_con_vecinas': loc.sort_values('minv', ascending=False)[['fna', 'nom_depto', 'minv']].head(8).to_dict('records'),
       'max_min_con_vecinas': int(loc.minv.max()),
       'mediana_9_de_julio_solo_sf': int(loc[loc.nom_depto == '9 de Julio'].min3.median()), 'mediana_9_de_julio_con_vecinas': int(loc[loc.nom_depto == '9 de Julio'].minv.median())}
# para cada localidad que mejora, qué hospital vecino le queda más cerca
hv = hosp[hosp.nivel == 'vecina'].reset_index(drop=True)
def mas_cercano_vec(pt):
    best = None
    for _, h in hv.iterrows():
        tt = tiempos(gpd.GeoDataFrame([h], crs=CRS)); m = en(gpd.GeoSeries([pt], crs=CRS), tt)[0][0]
        if best is None or m < best[1]: best = (h.ciudad, m)
    return best
tv_por = {h.ciudad: tiempos(gpd.GeoDataFrame([h], crs=CRS)) for _, h in hv.iterrows()}
mejor = loc[loc.min_vec < loc.min3].copy()
mejor['hospital_vecino'] = [min(tv_por, key=lambda k: en(gpd.GeoSeries([g], crs=CRS), tv_por[k])[0][0]) for g in mejor.geometry]
res['localidades_por_hospital_vecino'] = mejor.hospital_vecino.value_counts().to_dict()
pobv = {}
for k, t_ in tv_por.items(): hx['t_' + k] = en(p, t_)[0]
cols = ['t_' + k for k in tv_por]; hx['vec_cerca'] = hx[cols].idxmin(axis=1).str[2:]
res['personas_por_hospital_vecino'] = {k: int(round(v, -3)) for k, v in hx[gana].groupby('vec_cerca').population.sum().sort_values(ascending=False).items()}
vias.to_crs(4326)[['fuente', 'kmh', 'min3', 'minv', 'geometry']].to_file('datos/rutas_tiempo_con_vecinas.geojson', driver='GeoJSON', COORDINATE_PRECISION=5)
loc.to_crs(4326)[['fna', 'nom_depto', 'min3', 'minv', 'min_vec', 'ahorro', 'geometry']].to_file('datos/localidades_con_vecinas.geojson', driver='GeoJSON')
json.dump(res, open('datos/resumen_con_vecinas.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
