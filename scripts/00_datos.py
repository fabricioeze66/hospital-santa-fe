"""PARALELO SUR #06 · descarga de datos (deja todo en raw/, fuera del repositorio).
- IGN por WFS: rutas nacionales, provinciales, caminos terciarios, localidades BAHRA, provincias y agua.
- Hospitales: la capa del Ministerio de Salud "Efectores públicos por nivel de atención" está en la IDESF solo como
  servicio de mapas (WMS), sin descarga ni consulta. Por eso se recorre la provincia en teselas, se buscan los
  símbolos de tercer nivel (bordó) y de segundo nivel (coral) y se toma su centro. Los de tercer nivel se vuelven a
  pedir a 4 m por píxel para ubicarlos mejor y leer el nombre del rótulo, que después se pasa a mano a datos/hospitales.csv."""
import os, sys, json, urllib.request, numpy as np
from PIL import Image
from scipy import ndimage
from pyproj import Transformer
RAW = sys.argv[1] if len(sys.argv) > 1 else '../raw'; os.makedirs(RAW, exist_ok=True)
IGN = 'https://wms.ign.gob.ar/geoserver/ows?service=WFS&version=1.0.0&request=GetFeature&outputFormat=application/json&bbox=-63.6,-34.6,-58.2,-27.8&typeName=ign:'
for capa, nombre in (('vial_nacional', 'vial_nacional'), ('vial_provincial', 'vial_provincial'), ('vial_terciaria', 'vial_terciaria'),
                     ('localidad_bahra', 'localidad_bahra'), ('provincia', 'provincia'), ('areas_de_aguas_continentales_perenne', 'agua'),
                     ('areas_de_aguas_continentales_BH140', 'rios_area')):
    f = f'{RAW}/{nombre}.json'
    if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(IGN + capa, timeout=900).read()); print('IGN', capa)
WMS = ('https://aswe.santafe.gov.ar/idesf/wms?service=WMS&version=1.1.1&request=GetMap&layers=ms_efectores_x_nivel&styles=&srs=EPSG:22185'
       '&format=image/png&transparent=false&bbox={},{},{},{}&width={}&height={}')
COLORES = {'III': (164, 57, 99), 'II': (255, 118, 89)}
def simbolos(f, x0, y1, R, col):
    a = np.array(Image.open(f).convert('RGB')).astype(int); m = np.abs(a - col).sum(2) < 30
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=3))
    return [(x0 + (cx + .5) * R, y1 - (cy + .5) * R) for cy, cx in ndimage.center_of_mass(m, lab, range(1, n + 1))]
R, T = 50, 2000; pts = []; os.makedirs(f'{RAW}/scan', exist_ok=True)
for y1 in range(6950000, 6150000, -T * R):
    for x0 in range(5150000, 5750000, T * R):
        f = f'{RAW}/scan/{x0}_{y1}.png'
        if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(WMS.format(x0, y1 - T * R, x0 + T * R, y1, T, T), timeout=180).read())
        for nivel, col in COLORES.items(): pts += [{'nivel': nivel, 'x': x, 'y': y} for x, y in simbolos(f, x0, y1, R, col)]
t = Transformer.from_crs(22185, 4326, always_xy=True); final = []
for p in pts:
    if p['nivel'] == 'III':                       # segunda pasada a 4 m por píxel
        W, r = 1200, 4; x0, y1 = p['x'] - W * r / 2, p['y'] + W * r / 2; f = f'{RAW}/scan/z_{round(p["x"])}_{round(p["y"])}.png'
        if not os.path.exists(f): open(f, 'wb').write(urllib.request.urlopen(WMS.format(x0, y1 - W * r, x0 + W * r, y1, W, W), timeout=180).read())
        for x, y in simbolos(f, x0, y1, r, COLORES['III']):
            lon, lat = t.transform(x, y)
            if not any(q['nivel'] == 'III' and abs(q['lon'] - lon) < 1e-4 and abs(q['lat'] - lat) < 1e-4 for q in final): final.append({'nivel': 'III', 'lon': lon, 'lat': lat})
    else:
        lon, lat = t.transform(p['x'], p['y']); final.append({'nivel': 'II', 'lon': lon, 'lat': lat})
json.dump(final, open(f'{RAW}/hospitales_detectados.json', 'w'), indent=1)
print('hospitales detectados:', sum(q['nivel'] == 'III' for q in final), 'de tercer nivel y', sum(q['nivel'] == 'II' for q in final), 'de segundo')
