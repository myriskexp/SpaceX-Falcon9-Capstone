# Verificacion de cifras

Generado por `analysis/build_charts.py`. Compara lo recalculado con el informe y la ficha.

| Cifra | Esperado | Recalculado | Fuente | Resultado |
|---|---|---|---|---|
| Lanzamientos en la tabla de 90 | 90 | 90 | informe lamina 7 | coincide |
| Fecha del primer registro (dataset_part_1) | 2010-06-04 | 2010-06-04 | cuaderno API | coincide |
| Fecha del ultimo registro (dataset_part_1) | 2020-11-05 | 2020-11-05 | cuaderno API; corte | coincide |
| Aterrizajes exitosos (60 de 90) | 60 | 60 | informe lamina 10 | coincide |
| Valores nulos de LandingPad | 26 | 26 | informe lamina 8 | coincide |
| Sitios (55/22/13) | {'CCAFS SLC 40': 55, 'KSC LC 39A': 22, 'VAFB SLC 4E': 13} | {'CCAFS SLC 40': 55, 'KSC LC 39A': 22, 'VAFB SLC 4E': 13} | informe lamina 10 | coincide |
| Resultados de aterrizaje | {'True ASDS': 41, 'None None': 19, 'True RTLS': 14, 'False ASDS': 6, 'True Ocean': 5, 'False Ocean': 2, 'None ASDS': 2, 'False RTLS': 1} | {'True ASDS': 41, 'None None': 19, 'True RTLS': 14, 'False ASDS': 6, 'True Ocean': 5, 'False Ocean': 2, 'None ASDS': 2, 'False RTLS': 1} | informe lamina 10 | coincide |
| Fallidos intentados (9) y sin intento (21) | (9, 21) | (9, 21) | calculo propio | coincide |
| Orbitas GTO 27, ISS 21, VLEO 14, PO 9, LEO 7, SSO 5, MEO 3 | {'GTO': 27, 'ISS': 21, 'VLEO': 14, 'PO': 9, 'LEO': 7, 'SSO': 5, 'MEO': 3} | {'GTO': 27, 'ISS': 21, 'VLEO': 14, 'PO': 9, 'LEO': 7, 'SSO': 5, 'MEO': 3} | cuaderno de limpieza | coincide |
| Seis primeros lanzamientos sin exito; vuelos 7 y 8 con exito | ([0, 0, 0, 0, 0, 0], [1, 1]) | ([0, 0, 0, 0, 0, 0], [1, 1]) | ficha / cuaderno | coincide |
| Fecha del vuelo 6 (enero de 2014, no 2013) | 2014-01-06 | 2014-01-06 | cuaderno de limpieza | coincide |
| SSO 5/5 | (5, 5) | (5, 5) | informe lamina 20 | coincide |
| VLEO 12/14 | (12, 14) | (12, 14) | informe lamina 20 | coincide |
| GTO tasa 52 % (27 lanzamientos) | (52, 27) | (52, 27) | informe lamina 20 | coincide |
| LEO: los dos primeros fallan y los demas tienen exito | ([0, 0], [1, 1, 1, 1, 1]) | ([0, 0], [1, 1, 1, 1, 1]) | informe lamina 21 | coincide |
| VLEO empieza en el vuelo 65 | 65 | 65 | informe lamina 21 | coincide |
| Carga > 8.000 kg: 20 exitos de 23 | (20, 23) | (20, 23) | informe lamina 22 | coincide |
| Cargas > 8.000 kg solo en PO, ISS y VLEO | ['ISS', 'PO', 'VLEO'] | ['ISS', 'PO', 'VLEO'] | informe lamina 22 | coincide |
| GTO: carga de 3.000 a 7.100 kg (min, max) | (3000, 7100) | (3000, 7076) | informe lamina 22 | **NO CUADRA** |
| VAFB sin cargas sobre 10.000 kg | True | True | informe lamina 19 | coincide |
| Tabla de 56: exitos 24 de 56 | (24, 56) | (24, 56) | informe lamina 39 | coincide |
| Tabla de 56 por sitio | {'KSC LC-39A': (10, 13), 'CCAFS LC-40': (7, 26), 'VAFB SLC-4E': (4, 10), 'CCAFS SLC-40': (3, 7)} | {'CCAFS LC-40': (7, 26), 'CCAFS SLC-40': (3, 7), 'KSC LC-39A': (10, 13), 'VAFB SLC-4E': (4, 10)} | informe laminas 36, 39 (VAFB y SLC-40 calculados) | coincide |
| Carga 0 a 5.000: 19/42 | (19, 42) | (19, 42) | informe lamina 41 | coincide |
| Carga 5.000 a 10.000: 5/14 | (5, 14) | (5, 14) | informe lamina 42 | coincide |
| FT: 12/15 y 4/9 | ((12, 15), (4, 9)) | ((12, 15), (4, 9)) | informe laminas 41 y 42 | coincide |
| Tabla geo (Folium) coincide con la del tablero | {'CCAFS LC-40': (7, 26), 'CCAFS SLC-40': (3, 7), 'KSC LC-39A': (10, 13), 'VAFB SLC-4E': (4, 10)} | {'CCAFS LC-40': (7, 26), 'CCAFS SLC-40': (3, 7), 'KSC LC-39A': (10, 13), 'VAFB SLC-4E': (4, 10)} | calculo propio | coincide |
| Intervalo 95 % Logistica/SVM/KNN 15/18 | (61, 94) | (61, 94) | ficha (Wilson recalculado) | coincide |
| Intervalo 95 % Arbol 17/18 | (74, 99) | (74, 99) | ficha (Wilson recalculado) | coincide |
| Intervalo 95 % Linea base 12/18 | (44, 84) | (44, 84) | ficha (Wilson recalculado) | coincide |
| Intervalo 95 % Exito global 60/90 | (56, 75) | (56, 76) | ficha (Wilson recalculado) | **NO CUADRA** |
| Distancia a coast (km) | 0.85 | 0.85 | informe lamina 13 | coincide |
| Distancia a highway (km) | 0.59 | 0.59 | informe lamina 13 | coincide |
| Distancia a rail (km) | 1.21 | 1.21 | informe lamina 13 | coincide |
| Distancia a city (km) | 51.47 | 51.47 | informe lamina 13 | coincide |

Total: 34 comprobaciones, 2 sin coincidir.
