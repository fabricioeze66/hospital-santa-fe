"""PARALELO SUR #06 · ¿Cuánto falta para el hospital?
Tiempo por ruta desde cada lugar de la provincia de Santa Fe hasta el hospital público de alta complejidad
(tercer nivel) más cercano, y hasta cualquier hospital con internación (segundo o tercer nivel).
Red vial del IGN (nacional, provincial y terciaria) armada como grafo; velocidades supuestas por tipo de camino."""
import sys, json
import numpy as np, pandas as pd, geopandas as gpd, networkx as nx
from scipy.spatial import cKDTree
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw'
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
for f in ('nacional', 'provincial', 'terciaria'):
    g = gpd.read_file(f'{RAW}/vial_{f}.json').to_crs(CRS)[['rst', 'geometry']]
    g = g[g.intersects(zona)].explode(index_parts=False); g['fuente'] = f; partes.append(g)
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
hosp = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.lon, hosp.lat), crs=4326).to_crs(CRS)
def tiempos(fuentes):
    d, i = arbol.query(np.c_[fuentes.geometry.x, fuentes.geometry.y])
    G.add_node('S')
    for dd, ii in zip(d, i):
        n = tuple(nodos[ii]); m = dd / 1000 / VACC * 60
        if not G.has_edge('S', n) or G['S'][n]['min'] > m: G.add_edge('S', n, min=m)
    t = nx.single_source_dijkstra_path_length(G, 'S', weight='min'); G.remove_node('S')
    return np.array([t.get(tuple(n), np.inf) for n in nodos])
t3 = tiempos(hosp[hosp.nivel == 'III']); t23 = tiempos(hosp)
def en(puntos, t):
    d, i = arbol.query(np.c_[puntos.x, puntos.y]); return t[i] + d / 1000 / VACC * 60, d

# tramos coloreados por tiempo (punto medio), solo dentro de la provincia
vias = vias[(vias.fuente != 'conector') & vias.intersects(sf)].copy(); vias['geometry'] = vias.intersection(sf)
vias = vias[~vias.is_empty & vias.geom_type.isin(['LineString', 'MultiLineString'])]
vias['min3'], _ = en(vias.geometry.interpolate(0.5, normalized=True), t3)
vias['min23'], _ = en(vias.geometry.interpolate(0.5, normalized=True), t23)
vias['min3'] = vias.min3.round(1); vias['min23'] = vias.min23.round(1)

# localidades del BAHRA
loc = gpd.read_file(f'{RAW}/localidad_bahra.json'); loc = loc[loc.nom_pcia == 'Santa Fe'].to_crs(CRS)
loc['geometry'] = loc.geometry.centroid
loc['min3'], loc['acceso_m'] = en(loc.geometry, t3); loc['min23'], _ = en(loc.geometry, t23)
loc['min3'] = loc.min3.round(); loc['min23'] = loc.min23.round()

# población: hexágonos de Kontur dentro de la provincia
hx = gpd.read_file(KONTUR, bbox=tuple(gpd.GeoSeries([sf], crs=CRS).to_crs(3857).total_bounds)).to_crs(CRS)
c = hx.representative_point(); hx = hx[c.within(sf)].copy(); hx = hx[hx.population > 0]
hx['min3'], _ = en(hx.representative_point(), t3); hx['min23'], _ = en(hx.representative_point(), t23)
pob = hx.population.sum()
def pct(col, lim): return round(float(hx.loc[hx[col] > lim, 'population'].sum() / pob * 100), 1)
def per(col, lim): return int(round(hx.loc[hx[col] > lim, 'population'].sum(), -3))
CL = [(0, 30), (30, 60), (60, 90), (90, 120), (120, 1e9)]
res = {'hospitales_tercer_nivel': int((hosp.nivel == 'III').sum()), 'ciudades_tercer_nivel': sorted(hosp[hosp.nivel == 'III'].ciudad.unique().tolist()),
       'hospitales_segundo_nivel': int((hosp.nivel == 'II').sum()), 'poblacion_kontur': int(round(pob, -3)), 'localidades': int(len(loc)),
       'por_clase_tercer_nivel': {f'{a}-{b if b < 1e9 else "mas"}': round(float(hx.loc[(hx.min3 >= a) & (hx.min3 < b), 'population'].sum() / pob * 100), 1) for a, b in CL},
       'pct_mas_60_tercer': pct('min3', 60), 'pct_mas_90_tercer': pct('min3', 90), 'pct_mas_120_tercer': pct('min3', 120),
       'personas_mas_60_tercer': per('min3', 60), 'personas_mas_120_tercer': per('min3', 120),
       'pct_mas_60_cualquiera': pct('min23', 60), 'pct_mas_30_cualquiera': pct('min23', 30),
       'localidades_mas_60_tercer': int((loc.min3 > 60).sum()), 'localidades_mas_120_tercer': int((loc.min3 > 120).sum()),
       'localidades_mas_180_tercer': int((loc.min3 > 180).sum()),
       'mas_lejanas': loc.sort_values('min3', ascending=False)[['fna', 'nom_depto', 'min3']].head(8).to_dict('records'),
       'max_min_tercer': int(loc.min3.max()), 'max_min_cualquiera': int(loc.min23.max())}
dep = loc.groupby('nom_depto').min3.median().sort_values(ascending=False)
res['deptos_mediana_min_tercer'] = {k: int(v) for k, v in dep.items()}
vias.to_crs(4326)[['fuente', 'kmh', 'min3', 'min23', 'geometry']].to_file('datos/rutas_tiempo.geojson', driver='GeoJSON', COORDINATE_PRECISION=5)
loc.to_crs(4326)[['fna', 'nom_depto', 'min3', 'min23', 'acceso_m', 'geometry']].to_file('datos/localidades_tiempo.geojson', driver='GeoJSON')
hosp.to_crs(4326).to_file('datos/hospitales.geojson', driver='GeoJSON')
gpd.GeoDataFrame({'nombre': ['Santa Fe']}, geometry=[sf], crs=CRS).to_crs(4326).to_file('datos/provincia.geojson', driver='GeoJSON')
hx.to_crs(4326)[['population', 'min3', 'min23', 'geometry']].to_file('datos/hexagonos_tiempo.geojson', driver='GeoJSON', COORDINATE_PRECISION=5)
json.dump(res, open('datos/resumen.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
