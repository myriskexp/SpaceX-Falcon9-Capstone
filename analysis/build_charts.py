"""Genera las graficas interactivas del capstone (Plotly y Folium) en ES y EN.

Salida: public/charts/<idioma>/<nombre>.html. Los HTML usan un plotly.min.js
compartido (public/plotly.min.js) y copias locales de Leaflet (public/vendor/),
sin CDN. Los mosaicos de los mapas vienen de OpenStreetMap y requieren internet.

Uso (desde la raiz del repo):
    python analysis/build_charts.py

Las cifras se recalculan desde analysis/data/ y se comparan con el informe y la
ficha. El resultado de esa comparacion queda en analysis/checks.md. Las cifras del
modelo (exactitud en prueba y matriz de confusion) se transcriben del informe: este
script NO reentrena ningun modelo.
"""
import math
import re
from pathlib import Path

import folium
import pandas as pd
import plotly.graph_objects as go
from folium.plugins import MarkerCluster
from folium.features import DivIcon

from i18n import LANGS, T, SUCCESS, FAIL

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "analysis" / "data"
OUT = ROOT / "public" / "charts"

NAVY, BLUE, TEAL, AMBER, GRAY, GREEN, RED = (
    "#1e3a5f", "#2563eb", "#0891b2", "#d97706", "#94a3b8", "#059669", "#dc2626",
)
SITE_COLORS = {"KSC LC-39A": BLUE, "CCAFS LC-40": AMBER, "VAFB SLC-4E": GREEN, "CCAFS SLC-40": "#7c3aed"}

CHECKS = []


def check(name, expected, got, source):
    ok = expected == got
    CHECKS.append((name, expected, got, source, ok))
    return ok


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (c - r) / d, 100 * (c + r) / d


d1 = pd.read_csv(DATA / "dataset_part_1.csv")
d2 = pd.read_csv(DATA / "dataset_part_2.csv")
geo = pd.read_csv(DATA / "spacex_launch_geo.csv")
dash = pd.read_csv(DATA / "spacex_launch_dash.csv", index_col=0)
dash = dash.rename(columns={"Flight Number": "flight", "Launch Site": "site", "class": "cls",
                            "Payload Mass (kg)": "payload", "Booster Version": "booster",
                            "Booster Version Category": "cat"})

SUCCESS_OUTCOMES = {"True ASDS", "True RTLS", "True Ocean"}
FAILED_OUTCOMES = {"False ASDS", "False RTLS", "False Ocean"}


def group_of(o):
    if o in SUCCESS_OUTCOMES:
        return 0
    if o in FAILED_OUTCOMES:
        return 1
    return 2


d2["group"] = d2["Outcome"].map(group_of)
d2["Date"] = pd.to_datetime(d2["Date"])


def finish(fig, lang, name, height_hint=None):
    fig.update_layout(
        separators=T[lang]["decimal"] + T[lang]["thousands"],
        font=dict(family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif", size=13, color="#334155"),
        paper_bgcolor="white", plot_bgcolor="white",
    )
    html = fig.to_html(
        full_html=True, include_plotlyjs="../../plotly.min.js",
        default_height="100%", default_width="100%",
        config={"responsive": True, "displaylogo": False,
                "modeBarButtonsToRemove": ["select2d", "lasso2d"]},
    )
    html = html.replace("<head>", "<head><style>html,body{height:100%;margin:0}</style>", 1)
    html = html.replace("<html>", f'<html lang="{lang}">', 1)
    (OUT / lang).mkdir(parents=True, exist_ok=True)
    (OUT / lang / f"{name}.html").write_text(html, encoding="utf-8")


def hbar(labels, values, colors, title, xtitle, lang, name, xmax=None):
    fig = go.Figure(go.Bar(
        y=labels, x=values, orientation="h", marker_color=colors, text=values, textposition="outside",
        hovertemplate="%{y}: %{x}<extra></extra>", cliponaxis=False,
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=14)), margin=dict(l=10, r=40, t=50, b=40),
        xaxis=dict(title=xtitle, range=[0, xmax] if xmax else None, gridcolor="#e2e8f0"),
        yaxis=dict(autorange="reversed", automargin=True), showlegend=False,
    )
    finish(fig, lang, name)


def datos_charts(lang):
    t = T[lang]
    sites = d2["LaunchSite"].value_counts()
    hbar(list(sites.index), list(sites.values), NAVY, t["site_chart"], t["launches"], lang, "datos-sitios", 65)
    orb = d2["Orbit"].value_counts()
    hbar(list(orb.index), list(orb.values), BLUE, t["orbit_chart"], t["launches"], lang, "datos-orbitas", 32)


def limpieza_chart(lang):
    t = T[lang]
    counts = d2["Outcome"].value_counts()
    order = ["True ASDS", "True RTLS", "True Ocean", "False ASDS", "False Ocean", "False RTLS", "None None", "None ASDS"]
    names = {0: t["g_ok"], 1: t["g_fail"], 2: t["g_none"]}
    colors = {0: GREEN, 1: AMBER, 2: GRAY}
    fig = go.Figure()
    for g in (0, 1, 2):
        cats = [o for o in order if group_of(o) == g]
        fig.add_trace(go.Bar(y=cats, x=[int(counts[o]) for o in cats], orientation="h", name=names[g],
                             marker_color=colors[g], text=[int(counts[o]) for o in cats], textposition="outside",
                             hovertemplate="%{y}: %{x}<extra>" + names[g] + "</extra>", cliponaxis=False))
    fig.update_layout(
        title=dict(text=t["outcome_chart"], font=dict(size=14)), barmode="overlay",
        margin=dict(l=10, r=40, t=50, b=70), xaxis=dict(title=t["launches"], range=[0, 50], gridcolor="#e2e8f0"),
        yaxis=dict(categoryorder="array", categoryarray=order, autorange="reversed", automargin=True),
        legend=dict(orientation="h", y=-0.22),
    )
    finish(fig, lang, "limpieza-resultados")


def strip(lang, name, xcol, xtitle, ycol, ytitle, title, order=None):
    t = T[lang]
    fig = go.Figure()
    for cls, label, color in ((1, SUCCESS[lang], GREEN), (0, FAIL[lang], RED)):
        sub = d2[d2["Class"] == cls]
        fig.add_trace(go.Scatter(
            x=sub[xcol], y=sub[ycol], mode="markers", name=label,
            marker=dict(color=color, size=9, opacity=0.75, line=dict(width=0.5, color="white")),
            customdata=list(zip(sub["Date"].dt.strftime("%Y-%m-%d"), sub["Serial"], sub["Outcome"], sub["FlightNumber"])),
            hovertemplate=(f"{ytitle}: %{{y}}<br>{xtitle}: %{{x}}<br>{t['hover_date']}: %{{customdata[0]}}<br>"
                           f"{t['hover_booster']}: %{{customdata[1]}}<br>{t['hover_outcome']}: %{{customdata[2]}}<extra></extra>"),
        ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=14)), margin=dict(l=10, r=20, t=50, b=60),
        xaxis=dict(title=xtitle, gridcolor="#e2e8f0"),
        yaxis=dict(title=ytitle, categoryorder="array", categoryarray=order, automargin=True, gridcolor="#f1f5f9"),
        legend=dict(orientation="h", y=-0.25),
    )
    finish(fig, lang, name)


def eda_charts(lang):
    t = T[lang]
    sites = list(d2["LaunchSite"].value_counts().index)
    orbits = list(d2["Orbit"].value_counts().index)
    strip(lang, "eda-vuelo-sitio", "FlightNumber", t["flight"], "LaunchSite", t["site"], t["flight_site"], sites)
    strip(lang, "eda-carga-sitio", "PayloadMass", t["payload"], "LaunchSite", t["site"], t["payload_site"], sites)
    strip(lang, "eda-vuelo-orbita", "FlightNumber", t["flight"], "Orbit", t["orbit"], t["flight_orbit"], orbits)
    strip(lang, "eda-carga-orbita", "PayloadMass", t["payload"], "Orbit", t["orbit"], t["payload_orbit"], orbits)
    g = d2.groupby("Orbit")["Class"].agg(["sum", "count"]).sort_values("count", ascending=False)
    g["rate"] = 100 * g["sum"] / g["count"]
    fig = go.Figure(go.Bar(
        x=g.index, y=g["rate"], marker_color=BLUE, text=[f"n={n}" for n in g["count"]], textposition="outside",
        customdata=list(zip(g["sum"], g["count"])),
        hovertemplate="%{x}: %{customdata[0]} / %{customdata[1]} (%{y:.1f}%)<extra></extra>", cliponaxis=False,
    ))
    fig.update_layout(
        title=dict(text=t["orbit_success"], font=dict(size=14)), margin=dict(l=10, r=20, t=50, b=50),
        xaxis=dict(title=t["orbit"]), yaxis=dict(title=t["rate"], range=[0, 115], gridcolor="#e2e8f0"), showlegend=False,
    )
    finish(fig, lang, "eda-tasa-orbita")


def rate_bar(df, key, lang, name, title, baseline):
    t = T[lang]
    df = df.copy()
    df["rate"] = 100 * df["k"] / df["n"]
    fig = go.Figure(go.Bar(
        y=df[key], x=df["rate"], orientation="h", marker_color=NAVY,
        text=[f"{r:.1f}%  ({k}/{n})".replace(".", t["decimal"]) for r, k, n in zip(df["rate"], df["k"], df["n"])],
        textposition="outside", cliponaxis=False,
        customdata=list(zip(df["k"], df["n"])),
        hovertemplate="%{y}: %{customdata[0]} / %{customdata[1]} (%{x:.1f}%)<extra></extra>",
    ))
    fig.add_vline(x=baseline, line_dash="dash", line_color="#64748b")
    fig.add_annotation(x=baseline, y=1.0, yref="paper", yanchor="bottom", showarrow=False, font=dict(size=11, color="#475569"),
                       text=f"{t['baseline']}: {baseline:.1f}%".replace(".", t["decimal"]))
    fig.update_layout(
        title=dict(text=title, font=dict(size=14), y=0.97), margin=dict(l=10, r=40, t=75, b=40),
        xaxis=dict(title=t["rate"], range=[0, 125], gridcolor="#e2e8f0"), yaxis=dict(autorange="reversed", automargin=True),
        showlegend=False,
    )
    finish(fig, lang, name)


def tablero_charts(lang):
    t = T[lang]
    site_order = ["KSC LC-39A", "CCAFS LC-40", "VAFB SLC-4E", "CCAFS SLC-40"]
    succ = dash.groupby("site")["cls"].agg(k="sum", n="count")
    base = 100 * dash["cls"].mean()
    rate_bar(succ.loc[["KSC LC-39A", "CCAFS SLC-40", "VAFB SLC-4E", "CCAFS LC-40"]].reset_index(), "site", lang,
             "mapas-tasa-sitio", t["site_rate"], base)
    cats = ["v1.0", "v1.1", "FT", "B4", "B5"]
    bc = dash.groupby("cat")["cls"].agg(k="sum", n="count").loc[cats].reset_index()
    rate_bar(bc, "cat", lang, "tablero-booster", t["booster_rate"], base)

    # Pastel con menu desplegable de sitio
    fig = go.Figure()
    fig.add_trace(go.Pie(labels=site_order, values=[int(succ.loc[s, "k"]) for s in site_order], sort=False,
                         marker=dict(colors=[SITE_COLORS[s] for s in site_order]), textinfo="label+percent",
                         hovertemplate="%{label}: %{value} (%{percent})<extra></extra>", visible=True))
    for s in site_order:
        k, n = int(succ.loc[s, "k"]), int(succ.loc[s, "n"])
        fig.add_trace(go.Pie(labels=[t["success"], t["failure"]], values=[k, n - k], sort=False,
                             marker=dict(colors=[GREEN, RED]), textinfo="label+value+percent",
                             hovertemplate="%{label}: %{value} (%{percent})<extra></extra>", visible=False))
    buttons = [dict(label=t["all_sites"], method="update",
                    args=[{"visible": [True] + [False] * 4}, {"title.text": t["pie_all"]}])]
    for i, s in enumerate(site_order):
        vis = [False] * 5
        vis[i + 1] = True
        buttons.append(dict(label=s, method="update", args=[{"visible": vis}, {"title.text": t["pie_site"].format(s)}]))
    fig.update_layout(
        title=dict(text=t["pie_all"], font=dict(size=14), y=0.96), margin=dict(l=10, r=10, t=100, b=20),
        updatemenus=[dict(type="dropdown", buttons=buttons, x=0.0, y=1.0, xanchor="left", yanchor="top",
                          pad=dict(t=40))],
        legend=dict(orientation="h", y=-0.02),
    )
    finish(fig, lang, "tablero-pastel")

    # Dispersion con menu de sitio y deslizador de rango de carga
    cat_colors = {"v1.0": GRAY, "v1.1": AMBER, "FT": BLUE, "B4": TEAL, "B5": "#7c3aed"}
    options = [(t["all_sites"], None)] + [(s, s) for s in site_order]
    fig = go.Figure()
    index = []
    for oi, (_, site) in enumerate(options):
        sub = dash if site is None else dash[dash["site"] == site]
        for c in cats:
            s = sub[sub["cat"] == c]
            fig.add_trace(go.Scatter(
                x=s["payload"], y=s["cls"], mode="markers", name=c, legendgroup=c,
                marker=dict(color=cat_colors[c], size=11, opacity=0.8, line=dict(width=0.5, color="white")),
                customdata=list(zip(s["site"], s["booster"], s["flight"])),
                hovertemplate=(f"{t['payload']}: %{{x:,.0f}}<br>{t['site']}: %{{customdata[0]}}<br>"
                               f"{t['hover_booster']}: %{{customdata[1]}}<br>#%{{customdata[2]}}<extra>{c}</extra>"),
                visible=(oi == 0),
            ))
            index.append(oi)
    n_cat = len(cats)
    site_buttons = []
    for oi, (label, _) in enumerate(options):
        site_buttons.append(dict(label=label, method="update",
                                 args=[{"visible": [i == oi for i in index]}]))
    range_buttons = [
        dict(label=t["range_all"], method="relayout", args=[{"xaxis.range": [-200, 10200]}]),
        dict(label=t["range_a"], method="relayout", args=[{"xaxis.range": [-200, 5000]}]),
        dict(label=t["range_b"], method="relayout", args=[{"xaxis.range": [5000, 10200]}]),
    ]
    fig.update_layout(
        title=dict(text=t["scatter"], font=dict(size=14), y=0.97), margin=dict(l=10, r=20, t=110, b=50),
        xaxis=dict(title=t["payload"], range=[-200, 10200], rangeslider=dict(visible=True, thickness=0.1), gridcolor="#e2e8f0"),
        yaxis=dict(title=t["outcome"], tickvals=[0, 1], ticktext=[t["failure"], t["success"]], range=[-0.4, 1.4]),
        updatemenus=[
            dict(type="dropdown", buttons=site_buttons, x=0.0, y=1.02, xanchor="left", yanchor="bottom"),
            dict(type="dropdown", buttons=range_buttons, x=0.52, y=1.02, xanchor="left", yanchor="bottom"),
        ],
        legend=dict(orientation="h", y=-0.58, x=0, title=dict(text=t["booster"] + ": ")),
    )
    assert len(fig.data) == len(options) * n_cat
    finish(fig, lang, "tablero-dispersion")


def modelos_charts(lang):
    t = T[lang]
    n = 18
    rows = [(t["m_lr"], 15, BLUE), (t["m_svm"], 15, BLUE), (t["m_knn"], 15, BLUE), (t["m_tree"], 17, TEAL), (t["m_base"], 12, GRAY)]
    vals, lo, hi = [], [], []
    for _, k, _ in rows:
        a, b = wilson(k, n)
        vals.append(100 * k / n)
        lo.append(100 * k / n - a)
        hi.append(b - 100 * k / n)
    fig = go.Figure(go.Bar(
        y=[r[0] for r in rows], x=vals, orientation="h", marker_color=[r[2] for r in rows],
        error_x=dict(type="data", symmetric=False, array=hi, arrayminus=lo, color="#1e293b", thickness=1.5, width=6),
        customdata=[(r[1], n, round(100 * r[1] / n - l, 0), round(100 * r[1] / n + h, 0)) for r, l, h in zip(rows, lo, hi)],
        hovertemplate="%{y}: %{customdata[0]}/%{customdata[1]} (%{x:.1f}%)<br>95%%: %{customdata[2]:.0f}% to %{customdata[3]:.0f}%<extra></extra>",
        text=[f"{r[1]}/{n}" for r in rows], textposition="inside", insidetextanchor="start", textfont=dict(color="white"),
    ))
    fig.add_vline(x=100 * 12 / 18, line_dash="dash", line_color="#64748b")
    fig.add_annotation(x=100 * 12 / 18, y=1.0, yref="paper", yanchor="bottom", showarrow=False,
                       font=dict(size=11, color="#475569"), text=t["baseline_always"])
    fig.update_layout(
        title=dict(text=t["models"], font=dict(size=14), y=0.97), margin=dict(l=10, r=20, t=75, b=40),
        xaxis=dict(title=t["accuracy"], range=[0, 105], gridcolor="#e2e8f0"), yaxis=dict(autorange="reversed", automargin=True),
        showlegend=False,
    )
    finish(fig, lang, "modelos-exactitud")

    z = [[12, 0], [1, 5]]
    xs = [t["act_ok"], t["act_fail"]]
    fig = go.Figure(go.Heatmap(
        z=z, x=xs, y=xs, colorscale=[[0, "#eff6ff"], [1, "#1e3a5f"]], showscale=False,
        text=z, texttemplate="%{text}", textfont=dict(size=28),
        hovertemplate=f"{t['actual']}: %{{y}}<br>{t['pred']}: %{{x}}<br>n = %{{z}}<extra></extra>",
    ))
    fig.update_layout(
        title=dict(text=t["conf"], font=dict(size=14)), margin=dict(l=10, r=20, t=50, b=40),
        xaxis=dict(title=t["pred"], side="bottom"), yaxis=dict(title=t["actual"], autorange="reversed"),
    )
    finish(fig, lang, "modelos-confusion")


def haversine(lat1, lon1, lat2, lon2):
    r = 6373.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl, dp = math.radians(lon2 - lon1), p2 - p1
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


SITE_LAT, SITE_LON = 28.563197, -80.576820
POINTS = {
    "coast": (28.5638, -80.56818, "blue"),
    "highway": (28.56324, -80.57076, "green"),
    "rail": (28.57114, -80.58528, "purple"),
    "city": (28.10469, -80.64784, "red"),
}
LOCAL_ASSETS = {
    "https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet.js": "../../vendor/leaflet.js",
    "https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet.css": "../../vendor/leaflet.css",
    "https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.1.0/leaflet.markercluster.js": "../../vendor/leaflet.markercluster.js",
    "https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.1.0/MarkerCluster.css": "../../vendor/MarkerCluster.css",
    "https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.1.0/MarkerCluster.Default.css": "../../vendor/MarkerCluster.Default.css",
}


def save_map(m, lang, name):
    html = m.get_root().render()
    kept = []
    for line in html.splitlines():
        m_url = re.search(r'(?:src|href)="(https?://[^"]+)"', line)
        if m_url and ("<script" in line or "<link" in line):
            url = m_url.group(1)
            if url in LOCAL_ASSETS:
                line = line.replace(url, LOCAL_ASSETS[url])
            elif "openstreetmap" in url:
                pass
            else:
                continue
        kept.append(line)
    html = "\n".join(kept)
    html = html.replace("<html>", f'<html lang="{lang}">', 1)
    assert "$(" not in html and "jquery" not in html.lower(), f"{name}: dependencia de jQuery"
    assert "cdn" not in html.lower(), f"{name}: queda un CDN"
    (OUT / lang).mkdir(parents=True, exist_ok=True)
    (OUT / lang / f"{name}.html").write_text(html, encoding="utf-8")


def legend_html(items):
    rows = "".join(
        f'<div><span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:{c};margin-right:6px"></span>{l}</div>'
        for c, l in items)
    return ('<div style="position:fixed;bottom:18px;left:12px;z-index:9999;background:white;padding:8px 10px;'
            'border:1px solid #cbd5e1;border-radius:6px;font:12px system-ui,sans-serif;color:#334155">' + rows + "</div>")


def label_icon(text, color):
    return DivIcon(icon_size=(160, 20), icon_anchor=(0, 0),
                   html=f'<div style="font:bold 12px system-ui,sans-serif;color:{color};white-space:nowrap;text-shadow:0 0 3px white,0 0 3px white">{text}</div>')


def mapas(lang):
    t = T[lang]
    sites = geo.groupby("Launch Site", as_index=False).first()
    m = folium.Map(location=[34.0, -100.0], zoom_start=4, tiles="OpenStreetMap", control_scale=True)
    for _, r in sites.iterrows():
        folium.Circle([r["Lat"], r["Long"]], radius=1500, color="#d35400", fill=True,
                      tooltip=t["map_sites_tip"].format(r["Launch Site"])).add_to(m)
        folium.Marker([r["Lat"], r["Long"]], icon=label_icon(r["Launch Site"], "#d35400")).add_to(m)
    save_map(m, lang, "mapas-sitios")

    m = folium.Map(location=[28.57, -80.60], zoom_start=10, tiles="OpenStreetMap", control_scale=True)
    cluster = MarkerCluster().add_to(m)
    for _, r in geo.iterrows():
        ok = int(r["class"]) == 1
        folium.CircleMarker([r["Lat"], r["Long"]], radius=8, color="white", weight=1, fill=True,
                            fill_color=GREEN if ok else RED, fill_opacity=0.9,
                            tooltip=f'{r["Launch Site"]} · #{int(r["Flight Number"])} · {t["map_ok"] if ok else t["map_fail"]}').add_to(cluster)
    m.get_root().html.add_child(folium.Element(legend_html([(GREEN, t["map_ok"]), (RED, t["map_fail"])])))
    save_map(m, lang, "mapas-ksc")

    m = folium.Map(location=[SITE_LAT, SITE_LON], zoom_start=11, tiles="OpenStreetMap", control_scale=True)
    folium.CircleMarker([SITE_LAT, SITE_LON], radius=8, color="#d35400", fill=True, fill_opacity=0.9,
                        tooltip="CCAFS SLC-40").add_to(m)
    names = {"coast": t["dist_coast"], "highway": t["dist_highway"], "rail": t["dist_rail"], "city": t["dist_city"]}
    for key, (lat, lon, color) in POINTS.items():
        km = haversine(SITE_LAT, SITE_LON, lat, lon)
        txt = f"{km:.2f} km".replace(".", t["decimal"])
        folium.PolyLine([[SITE_LAT, SITE_LON], [lat, lon]], color=color, weight=3, tooltip=f"{names[key]}: {txt}").add_to(m)
        folium.Marker([lat, lon], icon=label_icon(f"{names[key]}: {txt}", color)).add_to(m)
    save_map(m, lang, "mapas-proximidad")


def run_checks():
    n = len(d2)
    check("Lanzamientos en la tabla de 90", 90, n, "informe lamina 7")
    check("Fecha del primer registro (dataset_part_1)", "2010-06-04", str(d1["Date"].iloc[0]), "cuaderno API")
    check("Fecha del ultimo registro (dataset_part_1)", "2020-11-05", str(d1["Date"].iloc[-1]), "cuaderno API; corte")
    check("Aterrizajes exitosos (60 de 90)", 60, int(d2["Class"].sum()), "informe lamina 10")
    check("Valores nulos de LandingPad", 26, int(d2["LandingPad"].isna().sum()), "informe lamina 8")
    check("Sitios (55/22/13)", {"CCAFS SLC 40": 55, "KSC LC 39A": 22, "VAFB SLC 4E": 13},
          d2["LaunchSite"].value_counts().to_dict(), "informe lamina 10")
    oc = d2["Outcome"].value_counts().to_dict()
    check("Resultados de aterrizaje", {"True ASDS": 41, "None None": 19, "True RTLS": 14, "False ASDS": 6, "True Ocean": 5,
                                       "False Ocean": 2, "None ASDS": 2, "False RTLS": 1}, oc, "informe lamina 10")
    check("Fallidos intentados (9) y sin intento (21)", (9, 21), (int((d2.group == 1).sum()), int((d2.group == 2).sum())), "calculo propio")
    orb = d2["Orbit"].value_counts().to_dict()
    check("Orbitas GTO 27, ISS 21, VLEO 14, PO 9, LEO 7, SSO 5, MEO 3", {k: orb[k] for k in ("GTO", "ISS", "VLEO", "PO", "LEO", "SSO", "MEO")},
          {"GTO": 27, "ISS": 21, "VLEO": 14, "PO": 9, "LEO": 7, "SSO": 5, "MEO": 3}, "cuaderno de limpieza")
    first = d2.sort_values("FlightNumber")
    check("Seis primeros lanzamientos sin exito; vuelos 7 y 8 con exito", ([0] * 6, [1, 1]),
          (first["Class"].iloc[:6].tolist(), first["Class"].iloc[6:8].tolist()), "ficha / cuaderno")
    check("Fecha del vuelo 6 (enero de 2014, no 2013)", "2014-01-06", str(first["Date"].iloc[5].date()), "cuaderno de limpieza")
    g = d2.groupby("Orbit")["Class"].agg(["sum", "count"])
    check("SSO 5/5", (5, 5), (int(g.loc["SSO", "sum"]), int(g.loc["SSO", "count"])), "informe lamina 20")
    check("VLEO 12/14", (12, 14), (int(g.loc["VLEO", "sum"]), int(g.loc["VLEO", "count"])), "informe lamina 20")
    check("GTO tasa 52 % (27 lanzamientos)", (52, 27), (round(100 * g.loc["GTO", "sum"] / g.loc["GTO", "count"]), int(g.loc["GTO", "count"])), "informe lamina 20")
    leo = d2[d2["Orbit"] == "LEO"].sort_values("FlightNumber")["Class"].tolist()
    check("LEO: los dos primeros fallan y los demas tienen exito", ([0, 0], [1] * (len(leo) - 2)), (leo[:2], leo[2:]), "informe lamina 21")
    check("VLEO empieza en el vuelo 65", 65, int(d2[d2["Orbit"] == "VLEO"]["FlightNumber"].min()), "informe lamina 21")
    heavy = d2[d2["PayloadMass"] > 8000]
    check("Carga > 8.000 kg: 20 exitos de 23", (20, 23), (int(heavy["Class"].sum()), len(heavy)), "informe lamina 22")
    check("Cargas > 8.000 kg solo en PO, ISS y VLEO", ["ISS", "PO", "VLEO"], sorted(heavy["Orbit"].unique().tolist()), "informe lamina 22")
    gto = d2[d2["Orbit"] == "GTO"]["PayloadMass"]
    check("GTO: carga de 3.000 a 7.100 kg (min, max)", (3000, 7100), (round(gto.min()), round(gto.max())), "informe lamina 22")
    vaf = d2[d2["LaunchSite"] == "VAFB SLC 4E"]["PayloadMass"].max()
    check("VAFB sin cargas sobre 10.000 kg", True, bool(vaf <= 10000), "informe lamina 19")
    check("Tabla de 56: exitos 24 de 56", (24, 56), (int(dash["cls"].sum()), len(dash)), "informe lamina 39")
    s = dash.groupby("site")["cls"].agg(["sum", "count"])
    check("Tabla de 56 por sitio", {"KSC LC-39A": (10, 13), "CCAFS LC-40": (7, 26), "VAFB SLC-4E": (4, 10), "CCAFS SLC-40": (3, 7)},
          {k: (int(s.loc[k, "sum"]), int(s.loc[k, "count"])) for k in s.index}, "informe laminas 36, 39 (VAFB y SLC-40 calculados)")
    r1 = dash[(dash.payload >= 0) & (dash.payload <= 5000)]
    r2 = dash[(dash.payload >= 5000) & (dash.payload <= 10000)]
    check("Carga 0 a 5.000: 19/42", (19, 42), (int(r1.cls.sum()), len(r1)), "informe lamina 41")
    check("Carga 5.000 a 10.000: 5/14", (5, 14), (int(r2.cls.sum()), len(r2)), "informe lamina 42")
    ft1, ft2 = r1[r1.cat == "FT"], r2[r2.cat == "FT"]
    check("FT: 12/15 y 4/9", ((12, 15), (4, 9)), ((int(ft1.cls.sum()), len(ft1)), (int(ft2.cls.sum()), len(ft2))), "informe laminas 41 y 42")
    gk = geo.groupby("Launch Site")["class"].agg(["sum", "count"])
    check("Tabla geo (Folium) coincide con la del tablero", {k: (int(s.loc[k, "sum"]), int(s.loc[k, "count"])) for k in s.index},
          {k: (int(gk.loc[k, "sum"]), int(gk.loc[k, "count"])) for k in gk.index}, "calculo propio")
    for label, k, nn, lo, hi in (("Logistica/SVM/KNN 15/18", 15, 18, 61, 94), ("Arbol 17/18", 17, 18, 74, 99),
                                  ("Linea base 12/18", 12, 18, 44, 84), ("Exito global 60/90", 60, 90, 56, 75)):
        a, b = wilson(k, nn)
        check(f"Intervalo 95 % {label}", (lo, hi), (round(a), round(b)), "ficha (Wilson recalculado)")
    for key, rep in (("coast", 0.85), ("highway", 0.59), ("rail", 1.21), ("city", 51.47)):
        lat, lon, _ = POINTS[key]
        check(f"Distancia a {key} (km)", rep, round(haversine(SITE_LAT, SITE_LON, lat, lon), 2), "informe lamina 13")


def write_checks():
    lines = ["# Verificacion de cifras", "", "Generado por `analysis/build_charts.py`. Compara lo recalculado con el informe y la ficha.", "",
             "| Cifra | Esperado | Recalculado | Fuente | Resultado |", "|---|---|---|---|---|"]
    for name, exp, got, src, ok in CHECKS:
        lines.append(f"| {name} | {exp} | {got} | {src} | {'coincide' if ok else '**NO CUADRA**'} |")
    bad = [c for c in CHECKS if not c[4]]
    lines += ["", f"Total: {len(CHECKS)} comprobaciones, {len(bad)} sin coincidir."]
    (ROOT / "analysis" / "checks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-1:]))
    for c in bad:
        print("NO CUADRA:", c[0], "esperado", c[1], "recalculado", c[2])


if __name__ == "__main__":
    run_checks()
    for lang in LANGS:
        datos_charts(lang)
        limpieza_chart(lang)
        eda_charts(lang)
        tablero_charts(lang)
        modelos_charts(lang)
        mapas(lang)
    write_checks()
    print("Graficas escritas en", OUT)
