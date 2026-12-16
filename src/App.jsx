import { useEffect, useState } from "react";
import { content, REPO_URL } from "./content.js";
import myriskexpLogo from "./assets/myriskexp-logo.png";


const Section = ({ id, title, children }) => (
  <section id={id} className="mb-14 scroll-mt-20">
    <h2 className="text-2xl font-bold text-slate-800 border-b-2 border-blue-600 pb-2 mb-5">{title}</h2>
    {children}
  </section>
);

const SubSection = ({ title, children }) => (
  <div className="mb-8">
    <h3 className="text-lg font-semibold text-slate-700 mb-3">{title}</h3>
    {children}
  </div>
);

const KPI = ({ label, value, sub }) => (
  <div className="bg-gradient-to-br from-slate-50 to-blue-50 rounded-lg p-4 border border-slate-200 text-center">
    <div className="text-2xl font-bold text-blue-700">{value}</div>
    <div className="text-sm font-medium text-slate-600 mt-1">{label}</div>
    {sub && <div className="text-xs text-slate-500 mt-2 leading-snug">{sub}</div>}
  </div>
);

const Table = ({ headers, rows, total }) => (
  <div className="overflow-x-auto mb-3">
    <table className="w-full border-collapse text-sm">
      <thead>
        <tr>
          {headers.map((h, i) => (
            <th key={i} className="bg-slate-700 text-white px-3 py-2 text-left font-medium border border-slate-600 align-top">{h}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, i) => (
          <tr key={i} className={i % 2 === 0 ? "bg-white" : "bg-slate-50"}>
            {row.map((cell, j) => (
              <td key={j} className="px-3 py-2 border border-slate-200 text-slate-700 align-top">{cell}</td>
            ))}
          </tr>
        ))}
        {total && (
          <tr className="bg-blue-50 font-semibold">
            {total.map((cell, j) => (
              <td key={j} className="px-3 py-2 border border-slate-200 text-slate-800">{cell}</td>
            ))}
          </tr>
        )}
      </tbody>
    </table>
  </div>
);

const Callout = ({ type = "info", title, children }) => {
  const styles = {
    info: "bg-blue-50 border-blue-400 text-blue-900",
    warning: "bg-amber-50 border-amber-500 text-amber-900",
  };
  return (
    <div className={`border-l-4 ${styles[type]} p-4 rounded-r-lg mb-4 text-sm leading-relaxed`}>
      {title && <div className="font-semibold mb-1">{title}</div>}
      {children}
    </div>
  );
};

const Note = ({ children }) => <p className="text-xs text-slate-500 leading-relaxed mb-4">{children}</p>;

const useIsNarrow = () => {
  const [narrow, setNarrow] = useState(() => typeof window !== "undefined" && window.innerWidth < 640);
  useEffect(() => {
    const on = () => setNarrow(window.innerWidth < 640);
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);
  return narrow;
};

// Alto del iframe en escritorio y en móvil (px). Los HTML se generan con analysis/build_charts.py.
const CHART_HEIGHTS = {
  "datos-sitios": [230, 230],
  "datos-orbitas": [380, 380],
  "limpieza-resultados": [380, 400],
  "eda-vuelo-sitio": [380, 400],
  "eda-carga-sitio": [380, 400],
  "eda-tasa-orbita": [400, 400],
  "eda-vuelo-orbita": [520, 520],
  "eda-carga-orbita": [520, 520],
  "mapas-sitios": [380, 340],
  "mapas-ksc": [440, 400],
  "mapas-proximidad": [460, 400],
  "mapas-tasa-sitio": [300, 300],
  "tablero-pastel": [440, 420],
  "tablero-dispersion": [580, 600],
  "tablero-booster": [320, 320],
  "modelos-exactitud": [340, 340],
  "modelos-confusion": [360, 340],
};

const ChartFrame = ({ name, lang, title, alt }) => {
  const narrow = useIsNarrow();
  const [h, hm] = CHART_HEIGHTS[name];
  const descId = `desc-${name}`;
  return (
    <div className="border border-slate-200 rounded-lg bg-white overflow-hidden mb-2">
      <iframe
        key={`${lang}-${name}`}
        title={title}
        aria-describedby={descId}
        src={`${import.meta.env.BASE_URL}charts/${lang}/${name}.html`}
        loading="lazy"
        className="block w-full border-0"
        style={{ height: narrow ? hm : h }}
      />
      <p id={descId} className="sr-only">{alt || title}</p>
    </div>
  );
};

const Figure = ({ chart, lang, title, alt, finding }) => (
  <figure className="mb-6">
    <figcaption className="text-sm font-semibold text-slate-700 mb-2">{title}</figcaption>
    <ChartFrame name={chart} lang={lang} title={title} alt={alt} />
    <p className="text-sm text-slate-700 mt-2 leading-relaxed"><strong>→</strong> {finding}</p>
  </figure>
);

const Bullets = ({ items }) => (
  <ul className="list-disc pl-5 space-y-2 text-sm leading-relaxed mb-4">
    {items.map((b, i) => <li key={i}>{b}</li>)}
  </ul>
);

const Pairs = ({ items }) => (
  <ul className="space-y-2 text-sm leading-relaxed mb-4">
    {items.map(([label, text], i) => (
      <li key={i}><strong>{label}</strong> {text}</li>
    ))}
  </ul>
);

export default function App() {
  const [lang, setLang] = useState(() => {
    try {
      const saved = localStorage.getItem("sfc-lang");
      if (saved === "es" || saved === "en") return saved;
    } catch { /* sin almacenamiento */ }
    return typeof navigator !== "undefined" && navigator.language?.toLowerCase().startsWith("en") ? "en" : "es";
  });
  const [active, setActive] = useState("resumen");
  const t = content[lang];

  useEffect(() => {
    document.documentElement.lang = t.htmlLang;
    document.title = t.docTitle;
    try { localStorage.setItem("sfc-lang", lang); } catch { /* sin almacenamiento */ }
  }, [lang, t]);

  useEffect(() => {
    const ids = t.nav.map((n) => n.id);
    const onScroll = () => {
      let current = ids[0];
      for (const id of ids) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top < 120) current = id;
      }
      setActive(current);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [t]);

  const go = (id) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });


  return (
    <div className="min-h-screen flex flex-col bg-white font-sans text-slate-800">
      {/* Cabecera */}
      <header className="bg-gradient-to-r from-slate-900 via-slate-800 to-blue-900 text-white px-4 sm:px-6 py-8">
        <div className="max-w-5xl mx-auto">
          <div className="flex items-start justify-between gap-4 mb-4">
            <a href="https://github.com/myriskexp" target="_blank" rel="noreferrer" title="MyRiskExp">
              <img src={myriskexpLogo} alt="MyRiskExp" className="h-12 w-12 md:h-14 md:w-14 drop-shadow" />
            </a>
            <div className="flex rounded overflow-hidden border border-blue-300 text-xs font-semibold" role="group" aria-label={t.langLabel}>
              {["es", "en"].map((l) => (
                <button
                  key={l}
                  onClick={() => setLang(l)}
                  aria-pressed={lang === l}
                  className={`px-3 py-1.5 ${lang === l ? "bg-white text-blue-900" : "bg-transparent text-blue-100 hover:bg-white/10"}`}
                >
                  {l.toUpperCase()}
                </button>
              ))}
            </div>
          </div>
          <div className="text-xs tracking-wide text-blue-300 mb-3">{t.kicker}</div>
          <h1 className="text-2xl sm:text-3xl font-bold leading-tight">{t.title}</h1>
        </div>
      </header>

      {/* Navegación por anclas */}
      <nav className="sticky top-0 z-10 bg-white border-b border-slate-200 shadow-sm" aria-label="Secciones">
        <div className="max-w-5xl mx-auto overflow-x-auto">
          <div className="flex gap-1 py-2 px-2">
            {t.nav.map((s) => (
              <button
                key={s.id}
                onClick={() => go(s.id)}
                className={`px-3 py-1.5 rounded text-xs font-medium whitespace-nowrap transition-colors ${active === s.id ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-600 hover:bg-slate-200"}`}
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>
      </nav>

      <main className="flex-1 w-full max-w-5xl mx-auto px-4 sm:px-6 py-8">
        {/* Resumen */}
        <Section id="resumen" title={t.summary.title}>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-5">
            {t.summary.kpis.map((k, i) => <KPI key={i} {...k} />)}
          </div>
          <Pairs items={t.summary.items} />
          <Callout type="warning" title={t.warn.title}>
            <ul className="list-disc pl-5 space-y-1">
              {t.warn.items.map((w, i) => <li key={i}>{w}</li>)}
            </ul>
          </Callout>
        </Section>

        {/* Contexto */}
        <Section id="contexto" title={t.context.title}>
          <p className="text-sm leading-relaxed mb-3">{t.context.intro}</p>
          <ol className="list-decimal pl-5 space-y-2 text-sm leading-relaxed mb-4">
            {t.context.questions.map((q, i) => <li key={i}>{q}</li>)}
          </ol>
          <Note>{t.context.note}</Note>
        </Section>

        {/* Datos */}
        <Section id="datos" title={t.data.title}>
          <p className="text-sm leading-relaxed mb-3">{t.data.intro}</p>
          <Table headers={t.data.srcHeaders} rows={t.data.srcRows} />
          <Note>{t.data.tablesNote}</Note>
          <Callout type="warning" title={t.data.cutoffTitle}>{t.data.cutoff}</Callout>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <ChartFrame name="datos-sitios" lang={lang} title={t.data.sitesChartTitle} />
            <ChartFrame name="datos-orbitas" lang={lang} title={t.data.orbitsChartTitle} />
          </div>
          <Note>{t.data.chartNote}</Note>
        </Section>

        {/* Limpieza */}
        <Section id="limpieza" title={t.clean.title}>
          <Pairs items={t.clean.items} />
          <SubSection title={t.clean.outcomeTitle}>
            <Table headers={t.clean.outcomeHeaders} rows={t.clean.outcomeRows} />
            <ChartFrame name="limpieza-resultados" lang={lang} title={t.clean.outcomeChartTitle} />
            <Note>{t.clean.outcomeNote}</Note>
            <Callout type="warning" title={t.clean.warnTitle}>{t.clean.warn}</Callout>
          </SubSection>
        </Section>

        {/* Exploración */}
        <Section id="eda" title={t.eda.title}>
          <p className="text-sm leading-relaxed mb-4">{t.eda.intro}</p>
          {t.eda.figs.map((fg) => <Figure key={fg.chart} lang={lang} {...fg} />)}
          <Callout type="info">{t.eda.caution}</Callout>
          <Callout type="warning" title={t.eda.noYearTitle}>{t.eda.noYear}</Callout>
          <SubSection title={t.eda.sqlTitle}>
            <Table headers={t.eda.sqlHeaders} rows={t.eda.sqlRows} />
            <Note>{t.eda.sqlNote}</Note>
          </SubSection>
        </Section>

        {/* Mapas */}
        <Section id="mapas" title={t.maps.title}>
          <p className="text-sm leading-relaxed mb-4">{t.maps.intro}</p>
          {t.maps.figs.map((fg) => <Figure key={fg.chart} lang={lang} {...fg} />)}
          <SubSection title={t.maps.distTitle}>
            <Table headers={t.maps.distHeaders} rows={t.maps.distRows} />
            <Note>{t.maps.distNote}</Note>
          </SubSection>
          <SubSection title={t.maps.siteTitle}>
            <Table headers={t.maps.siteHeaders} rows={t.maps.siteRows} total={t.maps.siteTotal} />
            <ChartFrame name="mapas-tasa-sitio" lang={lang} title={t.maps.siteChartTitle} />
            <Note>{t.maps.siteNote}</Note>
          </SubSection>
        </Section>

        {/* Tablero */}
        <Section id="tablero" title={t.dash.title}>
          <p className="text-sm leading-relaxed mb-3">{t.dash.intro}</p>
          <Bullets items={t.dash.controls} />
          <div>
            {t.dash.figs.map((fg) => <Figure key={fg.chart} lang={lang} {...fg} />)}
          </div>
          <ChartFrame name="tablero-booster" lang={lang} title={t.dash.boosterChartTitle} />
          <Note>{t.dash.boosterNote}</Note>
        </Section>

        {/* Modelos */}
        <Section id="modelos" title={t.models.title}>
          <Callout type="warning" title={t.warn.title}>
            <ul className="list-disc pl-5 space-y-1">
              {t.warn.items.slice(0, 4).map((w, i) => <li key={i}>{w}</li>)}
            </ul>
          </Callout>
          <p className="text-sm leading-relaxed mb-3">{t.models.intro}</p>
          <ol className="list-decimal pl-5 space-y-2 text-sm leading-relaxed mb-5">
            {t.models.steps.map((s, i) => <li key={i}>{s}</li>)}
          </ol>
          <Table headers={t.models.tableHeaders} rows={t.models.tableRows} />
          <Note>{t.models.overlap}</Note>
          <ChartFrame name="modelos-exactitud" lang={lang} title={t.models.chartTitle} />
          <Note>{t.models.chartNote}</Note>
          <SubSection title={t.models.confTitle}>
            <ChartFrame name="modelos-confusion" lang={lang} title={t.models.confTitle} />
            <Table headers={t.models.confHeaders} rows={t.models.confRows} />
            <Note>{t.models.confNote}</Note>
          </SubSection>
          <Callout type="warning" title={t.models.limitsTitle}>
            <ul className="list-disc pl-5 space-y-1">
              {t.models.limits.map((l, i) => <li key={i}>{l}</li>)}
            </ul>
          </Callout>
        </Section>

        {/* Conclusiones */}
        <Section id="conclusiones" title={t.conclusions.title}>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-emerald-300 bg-emerald-50 rounded-lg p-4">
              <h3 className="font-semibold text-emerald-900 mb-2">{t.conclusions.canTitle}</h3>
              <ul className="list-disc pl-5 space-y-2 text-sm leading-relaxed text-emerald-950">
                {t.conclusions.can.map((c, i) => <li key={i}>{c}</li>)}
              </ul>
            </div>
            <div className="border border-amber-400 bg-amber-50 rounded-lg p-4">
              <h3 className="font-semibold text-amber-900 mb-2">{t.conclusions.cannotTitle}</h3>
              <ul className="list-disc pl-5 space-y-2 text-sm leading-relaxed text-amber-950">
                {t.conclusions.cannot.map((c, i) => <li key={i}>{c}</li>)}
              </ul>
            </div>
          </div>
        </Section>

        {/* Cómo lo sabemos */}
        <Section id="como-sabemos" title={t.how.title}>
          <Pairs items={t.how.items} />
          <Callout type="info">
            <strong>{t.how.sourcesLabel}</strong> {t.how.sources}
          </Callout>
          <p className="text-sm text-slate-700">
            <strong>{t.how.code}.</strong> {t.how.codeText}{" "}
            <a className="underline text-blue-700 break-all" href={REPO_URL} target="_blank" rel="noreferrer">{REPO_URL}</a>
          </p>
        </Section>
      </main>

      <footer className="border-t border-slate-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 py-6 text-xs text-slate-500 space-y-1">
          <div>{t.footer.by}</div>
          <div>
            GitHub:{" "}
            <a className="underline" href="https://github.com/myriskexp" target="_blank" rel="noreferrer">
              https://github.com/myriskexp
            </a>
          </div>
          <div>{t.footer.rights}</div>
          <div>{t.footer.note}</div>
        </div>
      </footer>
    </div>
  );
}
