# Capstone IBM: aterrizaje de Falcon 9 / Falcon 9 landing

**ES** — Página bilingüe (ES/EN) de solo lectura que recorre un proyecto de curso (IBM Data Science Professional Certificate, Capstone): datos públicos de lanzamientos del Falcon 9, limpieza, exploración, mapas, tablero y modelos, con sus límites. No es un caso de cliente. Sitio con React 19, Vite 7 y Tailwind 3.4. **Todas las gráficas se generan en Python** (Plotly y Folium) como HTML interactivo y se incrustan con iframes. Los textos viven en `src/content.js`.

**EN** — Bilingual (ES/EN) read-only page walking through a course project (IBM Data Science Professional Certificate, Capstone): public Falcon 9 launch data, cleaning, exploration, maps, dashboard and models, with their limits. Not a client case. Site built with React 19, Vite 7 and Tailwind 3.4. **All charts are generated in Python** (Plotly and Folium) as interactive HTML and embedded with iframes. Texts live in `src/content.js`.

## Run / Ejecutar

```bash
npm install
npm run dev      # desarrollo
npm run build    # producción (dist/)
npm run lint
```

## Regenerar las gráficas / Regenerate the charts

Requiere Python con `plotly`, `folium`, `pandas`, `numpy` y `scipy` (ver `analysis/requirements.txt`).

```bash
python analysis/build_charts.py
```

- Salida: `public/charts/es/*.html` y `public/charts/en/*.html`. Comparten `public/plotly.min.js` y `public/vendor/` (Leaflet), sin CDN. Los mosaicos de los mapas vienen de OpenStreetMap y requieren internet.
- Datos en `analysis/data/`: tablas públicas del curso (`dataset_part_1/2/3.csv`, `spacex_launch_geo.csv`, descargadas del almacenamiento público del curso) y `spacex_launch_dash.csv`. Fecha de corte: último lanzamiento de `dataset_part_1.csv`, 2020-11-05.
- El script recalcula las cifras y las compara con el informe y la ficha; el resultado queda en `analysis/checks.md`. Las cifras del modelo (exactitud en prueba y matriz de confusión) se transcriben del informe: no se reentrena ningún modelo.

## Deploy / Despliegue

GitHub Pages via `.github/workflows/deploy.yml` (push a `main`). `vite.config.js` uses `base: '/SpaceX-Falcon9-Capstone/'`, so the repository must be named exactly `SpaceX-Falcon9-Capstone`. In Settings > Pages the source must be "GitHub Actions".

## Notes / Notas

- The 94.4% model result is published as is, with its warnings: model chosen on the test set, possible label leakage, decision tree without a fixed seed, course project. / El 94,4 % del modelo se publica tal cual, con sus advertencias.
- Not affiliated with IBM, SpaceX or Wikipedia. No IBM logos, templates or course text are used. / Sin vínculo con IBM, SpaceX ni Wikipedia; sin logos, plantillas ni texto de IBM.
- Logo: `src/assets/myriskexp-logo.png`, shown in the header.
