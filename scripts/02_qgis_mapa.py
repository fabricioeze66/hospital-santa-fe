# -*- coding: utf-8 -*-
"""PARALELO SUR #06 · ¿Cuánto falta para el hospital? Simboliza en QGIS la red vial de Santa Fe según el tiempo
hasta el hospital público de alta complejidad más cercano y renderiza capas transparentes para el diseño.
Correr en la consola de Python de QGIS."""
import os, json
from qgis.core import (QgsProject, QgsVectorLayer, QgsFillSymbol, QgsLineSymbol, QgsRendererCategory, QgsCategorizedSymbolRenderer,
    QgsGraduatedSymbolRenderer, QgsRendererRange, QgsSingleSymbolRenderer, QgsMapSettings, QgsMapRendererParallelJob,
    QgsRectangle, QgsCoordinateReferenceSystem, QgsProperty, QgsSymbolLayer, QgsFeatureRequest)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor

B = r'C:\Users\pc\geopython\hospital-santa-fe'                  # carpeta del repositorio
D = os.path.join(B, 'datos'); OUT = os.path.join(B, 'capas'); os.makedirs(OUT, exist_ok=True)
CRS = QgsCoordinateReferenceSystem('EPSG:5347')
CLASES = [(0, 30, '#F2B705', 'menos de 30 min'), (30, 60, '#E8861A', '30 min a 1 h'), (60, 90, '#D7262E', '1 h a 1 h 30'),
          (90, 120, '#8E1B22', '1 h 30 a 2 h'), (120, 999, '#141414', 'más de 2 h')]

# 1) provincias: Santa Fe en papel, las vecinas un poco más oscuras
pv = QgsVectorLayer(os.path.join(D, 'provincias_vecinas.geojson'), 'Provincias', 'ogr')
cats = [QgsRendererCategory('Provincia de Santa Fe', QgsFillSymbol.createSimple({'color': '0,0,0,0', 'outline_color': '20,20,20,255', 'outline_width': '0.5'}), 'Santa Fe')]
otro = QgsFillSymbol.createSimple({'color': '138,132,122,60', 'outline_color': '110,104,95,255', 'outline_width': '0.25', 'outline_style': 'dash'})
r = QgsCategorizedSymbolRenderer('fna', cats); r.setSourceSymbol(otro.clone()); r.addCategory(QgsRendererCategory('', otro, 'Otras', True))
pv.setRenderer(r)
# 2) agua
agua = QgsVectorLayer(os.path.join(D, 'agua.geojson'), 'Agua', 'ogr')
agua.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color': '169,189,187,255', 'outline_style': 'no'})))
# 3) rutas graduadas por minutos al tercer nivel; el ancho depende del tipo de camino
rutas = QgsVectorLayer(os.path.join(D, 'rutas_tiempo.geojson'), 'Tiempo al hospital de alta complejidad', 'ogr')
rangos = []
for a, b, col, et in CLASES:
    s = QgsLineSymbol.createSimple({'color': col, 'width': '0.3', 'capstyle': 'round'})
    s.symbolLayer(0).setDataDefinedProperty(QgsSymbolLayer.PropertyStrokeWidth, QgsProperty.fromExpression(
        "CASE WHEN \"fuente\"='nacional' THEN 0.9 WHEN \"fuente\"='provincial' THEN 0.6 ELSE 0.22 END"))
    rangos.append(QgsRendererRange(a, b, s, et))
gr = QgsGraduatedSymbolRenderer('min3', rangos)
gr.setOrderByEnabled(True)
from qgis.core import QgsFeatureRequest
gr.setOrderBy(QgsFeatureRequest.OrderBy([QgsFeatureRequest.OrderByClause("CASE WHEN \"fuente\"='terciaria' THEN 0 WHEN \"fuente\"='provincial' THEN 1 ELSE 2 END", True)]))
rutas.setRenderer(gr)

pr = QgsProject(); pr.setCrs(CRS)
for l in (pv, agua, rutas): pr.addMapLayer(l)
pr.write(os.path.join(B, 'hospital_santa_fe.qgz'))

EXT = QgsRectangle(5226000, 6183000, 5619000, 6912000)          # provincia con un margen chico
W = 2160; H = round(W * EXT.height() / EXT.width())
def render(capas, nombre, fondo=QColor(0, 0, 0, 0)):
    ms = QgsMapSettings(); ms.setLayers(capas); ms.setDestinationCrs(CRS); ms.setOutputSize(QSize(W, H))
    ms.setOutputDpi(300); ms.setBackgroundColor(fondo); ms.setExtent(EXT)
    j = QgsMapRendererParallelJob(ms); j.start(); j.waitForFinished(); j.renderedImage().save(os.path.join(OUT, nombre), 'PNG')
    v = ms.visibleExtent(); return {'xmin': v.xMinimum(), 'ymin': v.yMinimum(), 'xmax': v.xMaximum(), 'ymax': v.yMaximum(), 'w': W, 'h': H}
info = {'provincias': render([pv], 'provincias.png'), 'agua': render([agua], 'agua.png'), 'rutas': render([rutas], 'rutas.png'), 'crs': 'EPSG:5347'}
render([rutas, agua, pv], 'mapa_qgis.png', QColor('#EDE6D6'))
json.dump(info, open(os.path.join(OUT, 'extension.json'), 'w'), indent=1)
print('PARALELO SUR #06 · capas listas en', OUT)
