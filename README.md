# ¿Cuánto falta para el hospital? · Paralelo Sur #06

Tiempo en auto, por rutas y caminos, desde cada lugar de la provincia de Santa Fe hasta el **hospital público de alta complejidad** más cercano. Carrusel e historias de Instagram de [Paralelo Sur](https://www.instagram.com/paralelosur26/).

![Mapa](salidas/paralelosur_06_1_mapa.jpg)

## Resultados

Hay 11 hospitales públicos de tercer nivel en 5 ciudades: Rosario, Santa Fe, Rafaela, Reconquista y Venado Tuerto.

| Tiempo hasta el más cercano | Población |
|---|---|
| menos de 30 min | 61.6 % |
| 30 min a 1 h | 20.9 % |
| 1 h a 1 h 30 | 11.3 % |
| 1 h 30 a 2 h | 3.7 % |
| más de 2 h | 2.4 % |

- Unas 650 mil personas, el 17.5 %, viven a más de 1 hora.
- Mediana por departamento: 9 de Julio 3 h 10, Garay 1 h 11, San Javier 1 h 55; Rosario 20 min.
- Hasta cualquier hospital con internación, segundo o tercer nivel, solo el 0.5 % queda a más de 1 hora.

Localidades más lejos:

| Localidad | Departamento | Tiempo |
|---|---|---|
| Gato Colorado | 9 de Julio | 4 h 17 |
| Gregoria Pérez de Denis | 9 de Julio | 4 h 02 |
| Santa Margarita | 9 de Julio | 3 h 53 |
| Villa Minetti | 9 de Julio | 3 h 25 |
| San Bernardo | 9 de Julio | 3 h 14 |
| Pozo Borrado | 9 de Julio | 3 h 07 |
| Los Amores | Vera | 3 h 02 |
| Cañada Ombú | Vera | 2 h 43 |

## Datos

- **Hospitales**: capa *Efectores públicos de salud por nivel de atención (2025)* del Ministerio de Salud de Santa Fe, publicada como servicio de mapas en la IDESF. Como la capa no se puede descargar, la ubicación de cada hospital se tomó del símbolo de tercer y segundo nivel en el mapa oficial (`datos/hospitales.csv`). Los de tercer nivel se ubicaron con unos 5 m de error; los de segundo, con unos 50 m.
- **Red vial**: rutas nacionales, provinciales y caminos terciarios del IGN, por WFS.
- **Localidades**: BAHRA, IGN.
- **Población**: Kontur Population para Argentina (diciembre 2026), hexágonos H3 de unos 400 m.
- **Agua y provincias**: IGN.

## Cómo se hizo

1. `scripts/00_datos.py` baja la red vial, las localidades, las provincias y el agua del IGN, y toma los hospitales del servicio de mapas de la IDESF.
2. `scripts/01_tiempos.py` arma la red como un grafo: corta las líneas en cada cruce, une las puntas sueltas a menos de 150 m y le da a cada tramo una velocidad según el tipo de camino. Con Dijkstra desde todos los hospitales a la vez calcula el tiempo al más cercano para cada tramo, cada localidad y cada hexágono de población, y escribe `datos/resumen.json`.
3. `scripts/02_qgis_mapa.py` se corre en la consola de Python de QGIS: pinta cada ruta según el tiempo y exporta las capas a `capas/`.
4. `scripts/03_carrusel.py` y `scripts/04_historias.py` arman los SVG en `diseno/`, con capas para Inkscape y los textos en trazos. Las historias 1 y 2 son una sola imagen partida en dos.

**Velocidades**: asfalto nacional 90 km/h, asfalto provincial 80, ripio 50, tierra 35, caminos terciarios asfaltados 60 y 30 km/h para el último tramo hasta la ruta.

**Límites**: es un auto particular sin tránsito y con caminos secos; con lluvia los caminos de tierra pueden ser intransitables. No incluye ambulancias, aviones sanitarios ni derivaciones. Solo cuenta hospitales públicos santafesinos: no incluye sanatorios privados ni hospitales de otras provincias. El tercer nivel incluye tres hospitales pediátricos, que están en ciudades que también tienen hospital de adultos.

## Y si se cuentan los hospitales de las provincias vecinas

Después del posteo nos preguntaron qué pasa si también se cuentan los hospitales públicos de referencia, con terapia intensiva, de Entre Ríos, Chaco, Corrientes, Córdoba y Buenos Aires que quedan cerca del límite. Están en `datos/hospitales_vecinas.csv`, ubicados con OpenStreetMap.

- La población a más de una hora baja del 17,5 % al 16,2 %: unas 46.000 personas menos.
- El 6 % de los santafesinos, unas 221.000 personas en 52 localidades, tiene más cerca un hospital de otra provincia.
- La diferencia más grande está en el norte del departamento 9 de Julio: en Gato Colorado el tiempo baja de unas 4 horas a 2.

`scripts/06_con_vecinas.py` repite el cálculo con esos hospitales, `scripts/07_capa_vecinas.py` arma la capa y `scripts/08_historias_vecinas.py` las dos historias de respuesta, en `diseno/historia_06_4_vecinas_mapas.svg` y `diseno/historia_06_5_vecinas_numeros.svg`. Que un hospital esté más cerca no quiere decir que la derivación entre provincias sea simple.

## Licencia

Código MIT. Diseño y mapas CC BY 4.0, citando a Paralelo Sur.
