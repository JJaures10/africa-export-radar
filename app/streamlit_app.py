"""Africa Export Radar — НИРС dashboard: African markets grouped by import profile.

MOCKUP: runs on fictional data until the UN Comtrade data is collected.
Run: streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clustering import cluster_names, cluster_profiles, product_fit, run  # noqa: E402

MOCK = True  # switched off once real data is plugged in
PALETTE = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6", "#0ea5e9", "#ec4899"]

T = {
    "ru": {
        "title": "Радар экспортных возможностей России в Африке",
        "subtitle": "Кластеризация стран Африки по структуре импорта · НИРС",
        "mock": "МАКЕТ — все данные вымышлены и служат только для проверки дизайна",
        "lang": "Язык", "method": "Метод", "kmeans": "K-средних", "ward": "Иерархическая (Уорд)",
        "k": "Число кластеров", "countries": "Страны", "groups": "Кластеры",
        "silhouette": "Силуэт", "best_product": "Лучшая связка",
        "tab_map": "🗺️ Карта", "tab_groups": "🧩 Кластеры", "tab_products": "🎯 Российские товары",
        "tab_method": "🔬 Метод",
        "group": "Кластер", "imports": "Импорт", "top_imports": "Главные статьи импорта",
        "country_card": "Карточка страны", "pick_country": "Выберите страну",
        "share": "Доля в импорте", "vs_avg": "Средняя по Африке",
        "gdp_pc": "ВВП/чел., $", "pop": "Нас., млн", "growth": "Рост имп.",
        "pick_group": "Выберите кластер", "members": "Страны кластера",
        "profile": "Профиль импорта: кластер vs Африка", "recommend": "Приоритетные товары России",
        "fit_title": "Соответствие «кластер × товар» (0–100)",
        "fit_help": "Насколько кластер импортирует товар выше среднего × конкурентоспособность России (RCA)",
        "rca_title": "Выявленное сравнительное преимущество России (RCA)",
        "pca_title": "Страны в 2D (метод главных компонент)",
        "dendro_title": "Дендрограмма (метод Уорда)",
        "quality_title": "Качество разбиения по числу кластеров",
        "islands": "Островные страны (нет на карте)",
        "fit": "Соответствие", "product": "Товар", "bn": "млрд $",
    },
    "fr": {
        "title": "Radar des opportunités d'export de la Russie en Afrique",
        "subtitle": "Regroupement des pays africains par structure d'importation · НИРС",
        "mock": "MAQUETTE — toutes les données sont fictives et servent uniquement au design",
        "lang": "Langue", "method": "Méthode", "kmeans": "K-means", "ward": "Hiérarchique (Ward)",
        "k": "Nombre de groupes", "countries": "Pays", "groups": "Groupes",
        "silhouette": "Silhouette", "best_product": "Meilleure combinaison",
        "tab_map": "🗺️ Carte", "tab_groups": "🧩 Groupes", "tab_products": "🎯 Produits russes",
        "tab_method": "🔬 Méthode",
        "group": "Groupe", "imports": "Importations", "top_imports": "Principales importations",
        "country_card": "Fiche pays", "pick_country": "Choisir un pays",
        "share": "Part des importations", "vs_avg": "Moyenne Afrique",
        "gdp_pc": "PIB/hab., $", "pop": "Population, M", "growth": "Croiss. imports",
        "pick_group": "Choisir un groupe", "members": "Pays du groupe",
        "profile": "Profil d'importation : groupe vs Afrique", "recommend": "Produits russes prioritaires",
        "fit_title": "Adéquation « groupe × produit » (0–100)",
        "fit_help": "Sur-importation du produit par le groupe × compétitivité de la Russie (RCA)",
        "rca_title": "Avantage comparatif révélé de la Russie (RCA)",
        "pca_title": "Les pays en 2D (analyse en composantes principales)",
        "dendro_title": "Dendrogramme (méthode de Ward)",
        "quality_title": "Qualité du regroupement selon le nombre de groupes",
        "islands": "Pays insulaires (absents de la carte)",
        "fit": "Adéquation", "product": "Produit", "bn": "Md $",
    },
    "en": {
        "title": "Russia's Export Opportunity Radar in Africa",
        "subtitle": "Clustering African countries by import structure · research project",
        "mock": "MOCKUP — all data is fictional and only used to test the design",
        "lang": "Language", "method": "Method", "kmeans": "K-means", "ward": "Hierarchical (Ward)",
        "k": "Number of clusters", "countries": "Countries", "groups": "Clusters",
        "silhouette": "Silhouette", "best_product": "Best match",
        "tab_map": "🗺️ Map", "tab_groups": "🧩 Clusters", "tab_products": "🎯 Russian products",
        "tab_method": "🔬 Method",
        "group": "Cluster", "imports": "Imports", "top_imports": "Top imports",
        "country_card": "Country profile", "pick_country": "Pick a country",
        "share": "Share of imports", "vs_avg": "Africa average",
        "gdp_pc": "GDP/cap., $", "pop": "Population, M", "growth": "Import growth",
        "pick_group": "Pick a cluster", "members": "Countries in cluster",
        "profile": "Import profile: cluster vs Africa", "recommend": "Priority Russian products",
        "fit_title": "Cluster × product fit (0–100)",
        "fit_help": "How much the cluster over-imports the product × Russia's competitiveness (RCA)",
        "rca_title": "Russia's revealed comparative advantage (RCA)",
        "pca_title": "Countries in 2D (principal component analysis)",
        "dendro_title": "Dendrogram (Ward's method)",
        "quality_title": "Clustering quality by number of clusters",
        "islands": "Island countries (not on the map)",
        "fit": "Fit", "product": "Product", "bn": "bn $",
    },
}

st.set_page_config(page_title="Africa Export Radar", page_icon="🌍", layout="wide")
st.markdown(
    """<style>
    .block-container {padding-top: 1.6rem;}
    .mock-banner {background:#fef3c7;border:1px solid #f59e0b;color:#92400e;padding:.5rem .9rem;
                  border-radius:.5rem;font-weight:600;margin-bottom:.8rem;}
    .chip {display:inline-block;padding:.15rem .6rem;margin:.15rem;border-radius:999px;
           font-size:.85rem;color:white;}
    div[data-testid="stMetricValue"] {font-size:1.7rem;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    df = pd.read_csv(ROOT / "data" / "mock" / "mock_country_profiles.csv")
    rca = pd.read_csv(ROOT / "data" / "mock" / "mock_russia_rca.csv")
    geo = json.loads((ROOT / "assets" / "africa.geojson").read_text())
    return df, rca, geo


df, rca, geo = load()
PRODUCT_COLS = rca["product"].tolist()

with st.sidebar:
    lang = st.radio("🌐", ["ru", "fr", "en"], horizontal=True,
                    format_func=lambda x: {"ru": "Русский", "fr": "Français", "en": "English"}[x])
    t = T[lang]
    method = st.radio(t["method"], ["kmeans", "ward"], format_func=lambda m: t[m])
    k = st.slider(t["k"], 3, 7, 5)

pname = dict(zip(rca["product"], rca[f"name_{lang}"]))
cname = f"name_{lang}"

res = run(df, PRODUCT_COLS, k, method)
df["cluster"] = res.labels
profiles = cluster_profiles(df, res.labels, PRODUCT_COLS)
names = cluster_names(profiles, pname)
fit = product_fit(profiles, rca)
color_of = {i: PALETTE[i % len(PALETTE)] for i in range(k)}
label_of = {i: f"{i + 1}. {names[i]}" for i in range(k)}
df["group_label"] = df["cluster"].map(label_of)

# ---------------- header ----------------
st.title(t["title"])
st.caption(t["subtitle"])
if MOCK:
    st.markdown(f"<div class='mock-banner'>⚠️ {t['mock']}</div>", unsafe_allow_html=True)

best = fit.stack().idxmax()
c1, c2, c3, c4 = st.columns(4)
c1.metric(t["countries"], len(df))
c2.metric(t["groups"], k)
c3.metric(t["silhouette"], f"{res.scores.set_index('k').loc[k, 'silhouette']:.2f}")
c4.metric(t["best_product"], pname[best[1]])
c4.caption(f"→ {t['group']} {best[0] + 1}")

tab_map, tab_groups, tab_products, tab_method = st.tabs(
    [t["tab_map"], t["tab_groups"], t["tab_products"], t["tab_method"]]
)


def top_imports(row: pd.Series, n: int = 3) -> str:
    s = row[PRODUCT_COLS].astype(float).sort_values(ascending=False).head(n)
    return "<br>".join(f"• {pname[p]}: {v:.0%}" for p, v in s.items())


def _rings(geom: dict) -> list[list[list[float]]]:
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]


def africa_map(df, geo, color_of, cname, t) -> go.Figure:
    """Map drawn from our own GeoJSON as filled shapes: no external tile or CDN needed."""
    shapes = {f["id"]: _rings(f["geometry"]) for f in geo["features"]}
    fig = go.Figure()
    for _, r in df.iterrows():
        if r.iso3 not in shapes:
            continue
        xs, ys = [], []
        for ring in shapes[r.iso3]:
            xs += [pt[0] for pt in ring] + [None]
            ys += [pt[1] for pt in ring] + [None]
        text = (f"<b>{r[cname]}</b><br>{r.group_label}<br>"
                f"{t['imports']}: {r.imports_bn_usd} {t['bn']}<br>"
                f"<i>{t['top_imports']}</i><br>{top_imports(r)}")
        fig.add_scatter(x=xs, y=ys, fill="toself", mode="lines", hoveron="fills",
                        fillcolor=color_of[int(r.cluster)], line=dict(color="white", width=0.8),
                        name=r[cname], text=text, hoverinfo="text", showlegend=False)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=0, b=0), dragmode="pan",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(bgcolor="white", font_size=13))
    return fig


# ---------------- map ----------------
with tab_map:
    left, right = st.columns([3, 2], gap="large")
    with left:
        fig = africa_map(df, geo, color_of, cname, t)
        st.plotly_chart(fig, use_container_width=True)
        legend = "".join(f"<span class='chip' style='background:{color_of[i]}'>{label_of[i]}</span>"
                         for i in range(k))
        st.markdown(legend, unsafe_allow_html=True)
        drawn = {f["id"] for f in geo["features"]}
        islands = df[~df["iso3"].isin(drawn)]
        st.caption(f"{t['islands']}: " + ", ".join(
            f"{r[cname]} ({t['group']} {r.cluster + 1})" for _, r in islands.iterrows()))

    with right:
        st.subheader(t["country_card"])
        default = int(df.index[df["iso3"] == "BEN"][0])
        country = st.selectbox(t["pick_country"], df.index, index=default,
                               format_func=lambda i: df.loc[i, cname])
        row = df.loc[country]
        g = int(row["cluster"])
        st.markdown(f"<span class='chip' style='background:{color_of[g]}'>{label_of[g]}</span>",
                    unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        m1.metric(t["gdp_pc"], f"{row.gdp_per_capita:,.0f}".replace(",", " "))
        m2.metric(t["pop"], f"{row.population_m:.1f}")
        m3.metric(t["growth"], f"{row.import_growth:+.1%}")
        comp = pd.DataFrame({
            t["product"]: [pname[p] for p in PRODUCT_COLS],
            row[cname]: row[PRODUCT_COLS].astype(float).values,
            t["vs_avg"]: df[PRODUCT_COLS].mean().values,
        }).sort_values(row[cname])
        fig = go.Figure()
        fig.add_bar(y=comp[t["product"]], x=comp[t["vs_avg"]], orientation="h", name=t["vs_avg"],
                    marker_color="#cbd5e1", hovertemplate="%{x:.0%}<extra></extra>")
        fig.add_bar(y=comp[t["product"]], x=comp[row[cname]], orientation="h", name=row[cname],
                    marker_color=color_of[g], hovertemplate="%{x:.0%}<extra></extra>")
        fig.update_layout(barmode="group", height=420, margin=dict(l=0, r=0, t=10, b=0),
                          xaxis_tickformat=".0%", legend=dict(orientation="h", y=-0.12),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- groups ----------------
with tab_groups:
    g = st.selectbox(t["pick_group"], range(k), format_func=lambda i: label_of[i])
    left, right = st.columns([2, 3], gap="large")
    with left:
        members = df[df["cluster"] == g].sort_values("imports_bn_usd", ascending=False)
        st.markdown(f"**{t['members']} ({len(members)})**")
        st.markdown("".join(f"<span class='chip' style='background:{color_of[g]}'>{n}</span>"
                            for n in members[cname]), unsafe_allow_html=True)
        st.markdown(f"**{t['recommend']}**")
        for p, v in fit.loc[g].sort_values(ascending=False).head(3).items():
            st.progress(int(v), text=f"{pname[p]} — {t['fit']} {int(v)}/100")
    with right:
        prof = profiles.loc[g] / profiles.mean()
        cats = [pname[p] for p in PRODUCT_COLS]
        fig = go.Figure()
        fig.add_scatterpolar(r=[1] * len(cats) + [1], theta=cats + cats[:1], name=t["vs_avg"],
                             line=dict(color="#94a3b8", dash="dot"))
        fig.add_scatterpolar(r=list(prof.values) + [prof.values[0]], theta=cats + cats[:1],
                             fill="toself", name=label_of[g], line=dict(color=color_of[g]),
                             hovertemplate="%{theta}: ×%{r:.2f}<extra></extra>")
        fig.update_layout(title=t["profile"], height=480, margin=dict(l=40, r=40, t=60, b=20),
                          polar=dict(radialaxis=dict(visible=True, tickformat=".1f")),
                          legend=dict(orientation="h", y=-0.08), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

# ---------------- products ----------------
with tab_products:
    heat = fit.copy()
    heat.index = [label_of[i] for i in heat.index]
    heat.columns = [pname[c] for c in heat.columns]
    fig = px.imshow(heat, text_auto=True, aspect="auto", color_continuous_scale="Blues",
                    labels=dict(color=t["fit"]))
    st.markdown(f"#### {t['fit_title']}")
    fig.update_layout(height=470, margin=dict(l=0, r=0, t=10, b=0),
                      paper_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(side="bottom", title=None, tickangle=-30)
    fig.update_yaxes(title=None)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(t["fit_help"])
    r = rca.assign(label=rca[f"name_{lang}"]).sort_values("russia_rca")
    fig = px.bar(r, x="russia_rca", y="label", orientation="h", text="russia_rca",
                 color=r["russia_rca"] >= 1,
                 color_discrete_map={True: "#2563eb", False: "#cbd5e1"})
    fig.add_vline(x=1, line_dash="dot", line_color="#64748b")
    fig.update_layout(title=t["rca_title"], height=400, showlegend=False,
                      margin=dict(l=0, r=0, t=50, b=0), xaxis_title="RCA", yaxis_title=None,
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

# ---------------- method ----------------
with tab_method:
    left, right = st.columns(2, gap="large")
    with left:
        pca = pd.DataFrame(res.coords, columns=["PC1", "PC2"]).assign(
            country=df[cname], group=df["group_label"])
        fig = px.scatter(pca, x="PC1", y="PC2", color="group", hover_name="country",
                         color_discrete_sequence=[color_of[i] for i in range(k)],
                         category_orders={"group": [label_of[i] for i in range(k)]})
        fig.update_traces(marker=dict(size=11, line=dict(width=1, color="white")))
        fig.update_layout(title=t["pca_title"], height=460, legend_title=None,
                          legend=dict(orientation="h", y=-0.2), margin=dict(l=0, r=0, t=50, b=0),
                          xaxis_title=f"PC1 ({res.explained[0]:.0%})",
                          yaxis_title=f"PC2 ({res.explained[1]:.0%})",
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        q = res.scores
        fig = go.Figure()
        fig.add_scatter(x=q["k"], y=q["silhouette"], mode="lines+markers", name=t["silhouette"],
                        line=dict(color="#2563eb"))
        fig.add_scatter(x=q["k"], y=q["davies_bouldin"], mode="lines+markers", name="Davies–Bouldin",
                        yaxis="y2", line=dict(color="#f59e0b"))
        fig.add_vline(x=k, line_dash="dot", line_color="#64748b")
        fig.update_layout(title=t["quality_title"], height=460, xaxis_title=t["k"],
                          yaxis=dict(title=t["silhouette"]),
                          yaxis2=dict(title="Davies–Bouldin", overlaying="y", side="right"),
                          legend=dict(orientation="h", y=-0.2), margin=dict(l=0, r=0, t=50, b=0),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    dend = ff.create_dendrogram(res.X, labels=df[cname].tolist(),
                                linkagefun=lambda _: res.linkage,
                                color_threshold=res.linkage[-(k - 1), 2])
    dend.update_layout(title=t["dendro_title"], height=460, margin=dict(l=0, r=0, t=50, b=120),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    dend.update_xaxes(tickangle=-60)
    st.plotly_chart(dend, use_container_width=True)
