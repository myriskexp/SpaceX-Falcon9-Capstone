# Capstone IBM: aterrizaje de Falcon 9 / Falcon 9 landing

**ES** — Página bilingüe (ES/EN) de solo lectura que recorre un proyecto de curso (IBM Data Science Professional Certificate, Capstone): datos públicos de lanzamientos del Falcon 9, limpieza, exploración, mapas, tablero y modelos, con sus límites. No es un caso de cliente. Construida con React 19, Vite 7, Tailwind 3.4 y Recharts 3.7. Los textos y las cifras de los gráficos están en `src/content.js`; las figuras estáticas, en `public/img/` (capturas del informe del proyecto).

**EN** — Bilingual (ES/EN) read-only page walking through a course project (IBM Data Science Professional Certificate, Capstone): public Falcon 9 launch data, cleaning, exploration, maps, dashboard and models, with their limits. Not a client case. Built with React 19, Vite 7, Tailwind 3.4 and Recharts 3.7. Texts and chart numbers live in `src/content.js`; static figures in `public/img/` (captures from the project report).

## Run / Ejecutar

```bash
npm install
npm run dev      # desarrollo
npm run build    # producción (dist/)
npm run lint
```

## Deploy / Despliegue

GitHub Pages via `.github/workflows/deploy.yml` (push a `main`). `vite.config.js` uses `base: '/SpaceX-Falcon9-Capstone/'`, so the repository must be named exactly `SpaceX-Falcon9-Capstone`. In Settings > Pages the source must be "GitHub Actions".

## Notes / Notas

- The 94.4% model result is published as is, with its warnings: model chosen on the test set, possible label leakage, decision tree without a fixed seed, course project. / El 94,4 % del modelo se publica tal cual, con sus advertencias.
- Not affiliated with IBM, SpaceX or Wikipedia. No IBM logos, templates or course text are used. / Sin vínculo con IBM, SpaceX ni Wikipedia; sin logos, plantillas ni texto de IBM.
- Logo: `src/assets/myriskexp-logo.png`, shown in the header.
