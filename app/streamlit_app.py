"""Africa Export Radar — dashboard of the research project (НИРС).

African countries grouped by import structure, and Russia's export opportunities in each group.
Shows the validated results of steps 3–11 (UN Comtrade + World Bank, 2019–2023).
Data files are prepared by scripts/step12_dashboard_data.py.

Run: streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dashboard"
REPO = "https://github.com/JJaures10/africa-export-radar"
COLOR = {1: "#f59e0b", 2: "#2563eb", 3: "#10b981"}
FAMILIES = ["cereals", "fats_oils", "food_other", "fuels", "fertilizers", "pharma", "chemicals",
            "plastics_rubber", "wood_paper", "textiles", "iron_steel", "metals_minerals",
            "machinery", "vehicles", "other"]

GROUP_TEXT = {
    1: {"en": "Developing agrarian markets", "ru": "Развивающиеся аграрные рынки",
        "d_en": "High fertilizer needs (×2.1); poorer, more populous countries (West Africa, Sahel, East Africa).",
        "d_ru": "Высокая потребность в удобрениях (×2,1); более бедные и многонаселённые страны "
                "(Западная Африка, Сахель, Восточная Африка)."},
    2: {"en": "Diversified middle-income economies", "ru": "Диверсифицированные экономики со средним доходом",
        "d_en": "Machinery, textiles and manufactures; few fertilizers (×0.6) (Southern Africa, Maghreb, Egypt, oil producers).",
        "d_ru": "Машины, текстиль и готовые изделия; мало удобрений (×0,6) "
                "(Южная Африка, Магриб, Египет, нефтедобывающие страны)."},
    3: {"en": "Small island and port states", "ru": "Малые островные и портовые государства",
        "d_en": "Food (×2.4), oils (×2.1), vehicles (×1.7); almost no fertilizers (×0.1).",
        "d_ru": "Продовольствие (×2,4), масла (×2,1), транспортные средства (×1,7); почти нет удобрений (×0,1)."},
}

T = {
    "ru": {
        "title": "Радар экспортных возможностей России в Африке",
        "subtitle": "Кластеризация 54 стран Африки по структуре импорта · UN Comtrade и Всемирный банк, 2019–2023 гг. · НИРС, ТПУ",
        "countries": "Страны", "groups": "Кластеры", "ru_share": "Доля России в импорте Африки",
        "best": "Лучшее соответствие",
        "tab_map": "🗺️ Карта", "tab_groups": "🧩 Кластеры", "tab_products": "🎯 Российские товары",
        "tab_method": "🔬 Метод",
        "group": "Кластер", "imports": "Импорт", "bn": "млрд $", "bn_yr": "млрд $/год",
        "country_card": "Карточка страны", "pick_country": "Выберите страну",
        "gdp_pc": "ВВП на душу, $", "pop": "Население, млн", "imp_bn": "Импорт, млрд $/год",
        "ru_share_c": "Доля России", "na": "н/д",
        "source_direct": "Данные страны (прямая статистика)",
        "source_mirror": "Зеркальная статистика (данные партнёров, с поправкой); страна отнесена к ближайшему кластеру",
        "uncertain": "неуверенное отнесение",
        "suppliers": "Главные поставщики", "share": "Доля в импорте", "avg": "Средняя по Африке",
        "map_note": "Бледный цвет — страны с зеркальной статистикой; ★ — неуверенное отнесение.",
        "islands": "Островные страны (нет на карте)",
        "pick_group": "Выберите кластер", "members": "Страны кластера",
        "pop_m": "Население, млн", "gdp_med": "Медианный ВВП на душу, $", "imports_g": "Импорт, млрд $/год",
        "ru_pos": "Доля России (место)",
        "profile": "Профиль импорта (× к типичной стране Африки)",
        "group_sup": "Поставщики кластера", "other": "Прочие",
        "recommend": "Приоритетные товары России для кластера",
        "untapped": "неиспользованный потенциал",
        "rca_title": "Мировой RCA России, 2019–2023",
        "rca_help": "RCA > 1: Россия специализируется на этой товарной группе (логарифмическая шкала).",
        "fit_title": "Оценка соответствия «кластер × товар» (0–1)",
        "fit_help": "Среднее геометрическое трёх оценок: потребность кластера, конкурентоспособность России (RCA), "
                    "свободная ниша (Россия представлена слабее, чем в мире). 0 — хотя бы одно условие не выполнено.",
        "matrix_title": "Приоритеты: соответствие и объём неиспользованного потенциала",
        "matrix_x": "Оценка соответствия", "matrix_y": "Неиспользованный потенциал, млрд $/год (лог.)",
        "presence_title": "Позиции России в Африке по товарным группам с RCA > 1",
        "col_family": "Товарная группа", "col_rca": "RCA мир", "col_af": "Доля в Африке",
        "col_world": "Доля в мире", "col_pres": "Индекс присутствия", "col_untapped": "Потенциал, млрд $/год",
        "k_title": "Выбор числа кластеров", "k_axis": "Число кластеров k",
        "silhouette": "Силуэт", "stability": "Устойчивость", "agreement": "Согласие k-means и Уорда",
        "pca_title": "Страны на первых двух главных компонентах (◇ — зеркальная статистика)",
        "method_text": """
**Данные.** Импорт 54 стран Африки по 96 главам ТН ВЭД (UN Comtrade, средние за 2019–2023 гг.), сведённым в 15 товарных групп;
ВВП на душу населения и численность населения (Всемирный банк). Для 11 стран без собственных данных использована зеркальная
статистика с поправкой на систематическое смещение.

**Кластеризация.** Доли импорта преобразованы методом CLR (композиционные данные), добавлены логарифмы ВВП на душу и населения.
Метод k-средних (1000 запусков) на 43 странах с прямыми данными; страны с зеркальной статистикой отнесены к ближайшему центру.
Принято k = 3: наибольшее устойчивое число кластеров (0,78) с максимальным согласием с методом Уорда (0,84).

**Возможности России.** Мировой RCA (Баласса), индекс присутствия России в Африке и интегральная оценка соответствия
«кластер × товарная группа».

**Ограничения.** Невысокие значения силуэта (0,19): кластеры — типовые профили, а не жёсткие границы. 15 укрупнённых групп;
не учитываются цены, логистика, платёжные каналы и санкции.
""",
        "links": "Код, данные и журнал исследования",
    },
    "en": {
        "title": "Russia's Export Opportunity Radar in Africa",
        "subtitle": "54 African countries grouped by import structure · UN Comtrade and World Bank, 2019–2023 · research project, TPU",
        "countries": "Countries", "groups": "Clusters", "ru_share": "Russia's share of Africa's imports",
        "best": "Best fit",
        "tab_map": "🗺️ Map", "tab_groups": "🧩 Clusters", "tab_products": "🎯 Russian products",
        "tab_method": "🔬 Method",
        "group": "Cluster", "imports": "Imports", "bn": "bn $", "bn_yr": "bn $/yr",
        "country_card": "Country profile", "pick_country": "Pick a country",
        "gdp_pc": "GDP per capita, $", "pop": "Population, M", "imp_bn": "Imports, bn $/yr",
        "ru_share_c": "Russia's share", "na": "n/a",
        "source_direct": "Country's own data (direct statistics)",
        "source_mirror": "Mirror data (partners' declarations, bias-corrected); country attached to the nearest cluster",
        "uncertain": "uncertain attachment",
        "suppliers": "Main suppliers", "share": "Share of imports", "avg": "Africa average",
        "map_note": "Pale colour: mirror-data countries; ★ uncertain attachment.",
        "islands": "Island countries (not on the map)",
        "pick_group": "Pick a cluster", "members": "Countries in the cluster",
        "pop_m": "Population, M", "gdp_med": "Median GDP per capita, $", "imports_g": "Imports, bn $/yr",
        "ru_pos": "Russia's share (rank)",
        "profile": "Import profile (× a typical African country)",
        "group_sup": "Suppliers of the cluster", "other": "Other",
        "recommend": "Priority Russian products for this cluster",
        "untapped": "untapped potential",
        "rca_title": "Russia's world RCA, 2019–2023",
        "rca_help": "RCA > 1: Russia is specialised in this product family (log scale).",
        "fit_title": "Cluster × product fit score (0–1)",
        "fit_help": "Geometric mean of three scores: the cluster's need, Russia's competitiveness (RCA), room in the market "
                    "(Russia less present than in the world). 0 = at least one condition fails.",
        "matrix_title": "Priorities: fit score and size of the untapped potential",
        "matrix_x": "Fit score", "matrix_y": "Untapped potential, bn $/yr (log)",
        "presence_title": "Russia's position in Africa, families with RCA > 1",
        "col_family": "Product family", "col_rca": "World RCA", "col_af": "Share in Africa",
        "col_world": "Share in world", "col_pres": "Presence index", "col_untapped": "Untapped, bn $/yr",
        "k_title": "Choosing the number of clusters", "k_axis": "Number of clusters k",
        "silhouette": "Silhouette", "stability": "Stability", "agreement": "k-means / Ward agreement",
        "pca_title": "Countries on the first two principal components (◇ mirror data)",
        "method_text": """
**Data.** Imports of 54 African countries by 96 HS chapters (UN Comtrade, 2019–2023 averages), grouped into 15 product families;
GDP per capita and population (World Bank). For 11 countries without their own data, bias-corrected mirror data is used.

**Clustering.** Import shares transformed with CLR (compositional data), plus log GDP per capita and log population.
k-means (1,000 starts) on the 43 countries with direct data; mirror-data countries attached to the nearest centre.
k = 3 retained: the largest stable number of clusters (0.78) with the best agreement with Ward's method (0.84).

**Russia's opportunities.** World RCA (Balassa), Russia's presence index in Africa and a cluster × product-family fit score.

**Limitations.** Modest silhouette (0.19): clusters are typical profiles, not sharp borders. 15 broad families;
prices, logistics, payment channels and sanctions are not taken into account.
""",
        "links": "Code, data and research log",
    },
}

st.set_page_config(page_title="Africa Export Radar", page_icon="🌍", layout="wide")
st.markdown(
    """<style>
    .block-container {padding-top: 1.6rem;}
    .chip {display:inline-block;padding:.15rem .6rem;margin:.15rem;border-radius:999px;
           font-size:.85rem;color:white;}
    .chip.pale {opacity:.55;}
    div[data-testid="stMetricValue"] {font-size:1.6rem;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    read = lambda name, **kw: pd.read_csv(DATA / f"{name}.csv", **kw)  # noqa: E731
    return {
        "countries": read("countries", index_col="iso3"),
        "groups": read("groups", index_col="cluster"),
        "profiles": read("profiles", index_col="cluster"),
        "suppliers": read("suppliers"),
        "families": read("families", index_col="family"),
        "fit": read("fit"),
        "k": read("k_selection"),
        "geo": json.loads((ROOT / "assets" / "africa.geojson").read_text()),
    }


D = load()
C, G, PROF, FAM, FIT = D["countries"], D["groups"], D["profiles"], D["families"], D["fit"]

with st.sidebar:
    lang = st.radio("🌐", ["ru", "en"], horizontal=True,
                    format_func=lambda x: {"ru": "Русский", "en": "English"}[x], key="lang")
    t = T[lang]
    st.markdown(f"[{t['links']}]({REPO})")

fname = FAM[f"name_{lang}"].to_dict()
cname = f"name_{lang}"
gname = {g: f"{g}. {GROUP_TEXT[g][lang]}" for g in COLOR}


def rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def chip(text: str, g: int, pale: bool = False) -> str:
    return f"<span class='chip{' pale' if pale else ''}' style='background:{COLOR[g]}'>{text}</span>"


def layout(fig: go.Figure, height: int, **kw) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=40, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", **kw)
    return fig


# ---------------- header ----------------
st.title(t["title"])
st.caption(t["subtitle"])
top = FIT.sort_values("fit_score", ascending=False).iloc[0]
ru_total = FAM["russia_sales_bn_usd"].sum() / FAM["imports_bn_usd"].sum()
m1, m2, m3, m4 = st.columns(4)
m1.metric(t["countries"], len(C))
m2.metric(t["groups"], len(G))
m3.metric(t["ru_share"], f"{ru_total:.1%}".replace(".", "," if lang == "ru" else "."))
best = FIT[FIT.cluster != 3].sort_values("fit_score", ascending=False).iloc[0]
m4.metric(t["best"], fname[best.family])
m4.caption(f"→ {t['group']} {int(best.cluster)}: {GROUP_TEXT[int(best.cluster)][lang]}")

tab_map, tab_groups, tab_products, tab_method = st.tabs(
    [t["tab_map"], t["tab_groups"], t["tab_products"], t["tab_method"]])


def num(x: float, digits: int = 1) -> str:
    s = f"{x:,.{digits}f}".replace(",", " ")
    return s.replace(".", ",") if lang == "ru" else s


def pct(x: float) -> str:
    return t["na"] if pd.isna(x) else num(100 * x, 1) + " %"


# ---------------- map ----------------
def _rings(geom: dict) -> list:
    return [geom["coordinates"][0]] if geom["type"] == "Polygon" else [p[0] for p in geom["coordinates"]]


def africa_map() -> go.Figure:
    """Drawn from our own GeoJSON as filled shapes: no map tiles or external service needed."""
    shapes = {f["id"]: _rings(f["geometry"]) for f in D["geo"]["features"]}
    fig = go.Figure()
    for iso, r in C.iterrows():
        if iso not in shapes:
            continue
        xs, ys = [], []
        for ring in shapes[iso]:
            xs += [p[0] for p in ring] + [None]
            ys += [p[1] for p in ring] + [None]
        g = int(r.cluster)
        mirror = r.source == "mirror"
        top3 = pd.Series({f: r[f"share_{f}"] for f in FAMILIES}).nlargest(3)
        text = (f"<b>{r[cname]}</b>{' ★' if r.uncertain is True else ''}<br>{gname[g]}<br>"
                f"{t['imports']}: {num(r.imports_bn_usd)} {t['bn_yr']}<br>"
                f"{t['ru_share_c']}: {pct(r.russia_share)}<br>"
                + "<br>".join(f"• {fname[f]}: {num(100 * v, 0)} %" for f, v in top3.items()))
        fig.add_scatter(x=xs, y=ys, fill="toself", mode="lines", hoveron="fills",
                        fillcolor=rgba(COLOR[g], 0.45 if mirror else 1), line=dict(color="white", width=0.8),
                        text=text, hoverinfo="text", showlegend=False)
        if mirror and r.uncertain is True:
            ring = shapes[iso][0]
            fig.add_scatter(x=[np.mean([p[0] for p in ring])], y=[np.mean([p[1] for p in ring])],
                            mode="text", text=["★"], hoverinfo="skip", showlegend=False)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    fig.update_layout(height=600, margin=dict(l=0, r=0, t=0, b=0), dragmode="pan",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(bgcolor="white", font_size=13))
    return fig


with tab_map:
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.plotly_chart(africa_map(), width="stretch")
        st.markdown("".join(chip(gname[g], g) for g in COLOR), unsafe_allow_html=True)
        drawn = {f["id"] for f in D["geo"]["features"]}
        isl = C[~C.index.isin(drawn)]
        st.caption(t["map_note"] + " " + f"{t['islands']}: " +
                   ", ".join(f"{r[cname]} ({t['group']} {int(r.cluster)})" for _, r in isl.iterrows()))
    with right:
        st.subheader(t["country_card"])
        order = C.sort_values(cname).index.tolist()
        iso = st.selectbox(t["pick_country"], order, index=order.index("BEN"),
                           format_func=lambda i: C.loc[i, cname], key="country")
        r = C.loc[iso]
        g = int(r.cluster)
        mirror = r.source == "mirror"
        st.markdown(chip(gname[g], g, pale=mirror) +
                    (f" ★ <i>{t['uncertain']}</i>" if r.uncertain is True else ""), unsafe_allow_html=True)
        st.caption(t["source_mirror"] if mirror else t["source_direct"])
        a, b = st.columns(2)
        a.metric(t["gdp_pc"], num(r.gdp_per_capita, 0))
        b.metric(t["pop"], num(r.population_m))
        c_, d = st.columns(2)
        c_.metric(t["imp_bn"], num(r.imports_bn_usd))
        d.metric(t["ru_share_c"], pct(r.russia_share))
        if isinstance(r[f"top_suppliers_{lang}"], str):
            st.markdown(f"**{t['suppliers']}:** {r[f'top_suppliers_{lang}']}")
        comp = pd.DataFrame({"f": [fname[f] for f in FAMILIES],
                             "country": [r[f"share_{f}"] for f in FAMILIES],
                             "avg": [C[f"share_{f}"].mean() for f in FAMILIES]}).sort_values("country")
        fig = go.Figure()
        fig.add_bar(y=comp.f, x=comp.avg, orientation="h", name=t["avg"], marker_color="#cbd5e1",
                    hovertemplate="%{x:.1%}<extra></extra>")
        fig.add_bar(y=comp.f, x=comp.country, orientation="h", name=r[cname], marker_color=COLOR[g],
                    hovertemplate="%{x:.1%}<extra></extra>")
        layout(fig, 460, barmode="group", xaxis_tickformat=".0%", title=t["share"],
               legend=dict(orientation="h", y=-0.08))
        st.plotly_chart(fig, width="stretch")

# ---------------- groups ----------------
with tab_groups:
    g = st.radio(t["pick_group"], list(COLOR), format_func=lambda i: gname[i], horizontal=True, key="group")
    row = G.loc[g]
    st.markdown(f"<h3 style='color:{COLOR[g]};margin-bottom:0'>{gname[g]}</h3>", unsafe_allow_html=True)
    st.caption(GROUP_TEXT[g][f"d_{lang}"])
    a, b, c_, d, e = st.columns(5)
    a.metric(t["countries"], int(row.n_countries))
    b.metric(t["pop_m"], num(row.population_m, 0))
    c_.metric(t["imports_g"], num(row.imports_bn_usd, 0))
    d.metric(t["gdp_med"], num(row.gdp_per_capita_median, 0))
    e.metric(t["ru_pos"], f"{pct(row.russia_market_share)} ({int(row.russia_supplier_rank)})")

    left, right = st.columns([2, 3], gap="large")
    with left:
        members = C[C.cluster == g].sort_values("imports_bn_usd", ascending=False)
        st.markdown(f"**{t['members']}**")
        st.markdown("".join(chip(m[cname] + (" ★" if m.uncertain is True else ""), g, m.source == "mirror")
                            for _, m in members.iterrows()), unsafe_allow_html=True)
        st.markdown(f"**{t['recommend']}**")
        rec = FIT[(FIT.cluster == g) & (FIT.fit_score > 0)].sort_values("fit_score", ascending=False).head(3)
        for _, x in rec.iterrows():
            st.progress(float(x.fit_score),
                        text=f"{fname[x.family]} — {num(x.fit_score, 2)} · {t['untapped']} ≈ "
                             f"{num(x.untapped_bn_usd, 2)} {t['bn_yr']}")
        s = D["suppliers"][D["suppliers"].cluster == g].sort_values("share")
        s = pd.concat([pd.DataFrame({f"name_{lang}": [t["other"]], "share": [1 - s.share.sum()]}), s])
        fig = px.bar(s, x="share", y=f"name_{lang}", orientation="h", text_auto=".0%")
        fig.update_traces(marker_color=[("#ef4444" if n in ("Россия", "Russia") else "#94a3b8")
                                        for n in s[f"name_{lang}"]])
        layout(fig, 360, title=t["group_sup"], xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig, width="stretch")
    with right:
        p = PROF.loc[g].rename(fname).sort_values()
        fig = go.Figure(go.Bar(
            y=p.index, x=np.log2(p.values), orientation="h",
            marker_color=[COLOR[g] if v >= 1 else "#cbd5e1" for v in p.values],
            text=[f"×{num(v, 1)}" for v in p.values], textposition="outside",
            hovertemplate="%{y}: %{text}<extra></extra>"))
        ticks = [0.125, 0.25, 0.5, 1, 2, 4]
        fig.update_xaxes(tickvals=np.log2(ticks), ticktext=[f"×{num(v, 2).rstrip('0').rstrip(',.')}" for v in ticks],
                         range=[-3.4, 2.2], zeroline=True, zerolinecolor="#64748b")
        layout(fig, 560, title=t["profile"])
        st.plotly_chart(fig, width="stretch")

# ---------------- products ----------------
with tab_products:
    left, right = st.columns(2, gap="large")
    with left:
        r = FAM.sort_values("rca")
        fig = go.Figure(go.Bar(y=r[f"name_{lang}"], x=r.rca, orientation="h",
                               marker_color=["#2563eb" if v > 1 else "#cbd5e1" for v in r.rca],
                               text=[num(v, 2) for v in r.rca], textposition="outside",
                               hovertemplate="%{y}: RCA %{x:.2f}<extra></extra>"))
        fig.add_vline(x=1, line_dash="dash", line_color="#ef4444")
        fig.update_xaxes(type="log", tickvals=[0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8],
                         ticktext=["0.05", "0.1", "0.25", "0.5", "1", "2", "4", "8"], range=[np.log10(0.03), np.log10(16)])
        layout(fig, 500, title=t["rca_title"])
        st.plotly_chart(fig, width="stretch")
        st.caption(t["rca_help"])
    with right:
        h = FIT.pivot(index="family", columns="cluster", values="fit_score")
        h = h.loc[h.max(axis=1).sort_values(ascending=False).index]
        fig = go.Figure(go.Heatmap(
            z=h.values, x=[f"{t['group']} {g}" for g in h.columns], y=[fname[f] for f in h.index],
            colorscale="Blues", zmin=0, zmax=1, showscale=False,
            text=[[num(v, 2) if v > 0 else "·" for v in rw] for rw in h.values], texttemplate="%{text}",
            hovertemplate="%{y} × %{x}: %{z:.2f}<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        layout(fig, 500, title=t["fit_title"])
        st.plotly_chart(fig, width="stretch")
        st.caption(t["fit_help"])

    p = FIT[FIT.fit_score > 0].copy()
    p["label"] = [f"{fname[f]} (G{c})" for f, c in zip(p.family, p.cluster)]
    p["y"] = p.untapped_bn_usd.clip(lower=0.005)
    p["grp"] = p.cluster.map(gname)
    fig = px.scatter(p, x="fit_score", y="y", color="grp", text="label", log_y=True,
                     color_discrete_map={gname[g]: COLOR[g] for g in COLOR},
                     category_orders={"grp": [gname[g] for g in COLOR]},
                     hover_data={"y": ":.2f", "fit_score": ":.2f", "grp": False, "label": False})
    fig.update_traces(textposition="top center", marker=dict(size=12), textfont_size=10)
    fig.add_vline(x=0.5, line_dash="dot", line_color="#94a3b8")
    fig.add_hline(y=0.1, line_dash="dot", line_color="#94a3b8")
    fig.update_yaxes(tickvals=[0.01, 0.1, 1, 4], ticktext=[num(v, 2).rstrip("0").rstrip(",.") for v in [0.01, 0.1, 1, 4]])
    layout(fig, 480, title=t["matrix_title"], xaxis_title=t["matrix_x"], yaxis_title=t["matrix_y"],
           legend=dict(orientation="h", y=-0.18, title=None))
    st.plotly_chart(fig, width="stretch")

    st.markdown(f"#### {t['presence_title']}")
    tb = FAM[FAM.rca > 1].sort_values("presence_index")
    st.dataframe(pd.DataFrame({
        t["col_family"]: tb[f"name_{lang}"],
        t["col_rca"]: tb.rca.round(2),
        t["col_af"]: tb.russia_market_share.map(pct),
        t["col_world"]: tb.russia_share_world_market.map(pct),
        t["col_pres"]: tb.presence_index.round(2),
        t["col_untapped"]: tb.untapped_bn_usd.round(2),
    }), hide_index=True, width="stretch")

# ---------------- method ----------------
with tab_method:
    st.markdown(t["method_text"])
    left, right = st.columns(2, gap="large")
    with left:
        k = D["k"]
        fig = go.Figure()
        for col, name, color in [("silhouette", t["silhouette"], "#2563eb"), ("stability", t["stability"], "#10b981"),
                                 ("agreement_kmeans_ward", t["agreement"], "#f59e0b")]:
            fig.add_scatter(x=k.k, y=k[col], mode="lines+markers", name=name, line=dict(color=color))
        fig.add_vline(x=3, line_dash="dash", line_color="#ef4444")
        layout(fig, 420, title=t["k_title"], xaxis_title=t["k_axis"], legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, width="stretch")
    with right:
        fig = go.Figure()
        for g in COLOR:
            m = C[C.cluster == g]
            fig.add_scatter(x=m.pc1, y=m.pc2, mode="markers+text", name=gname[g], text=m.index,
                            hovertext=m[cname], hoverinfo="text", textposition="top center",
                            textfont=dict(size=8, color="#64748b"),
                            marker=dict(size=9, color=COLOR[g],
                                        symbol=["diamond-open" if s == "mirror" else "circle" for s in m.source]))
        layout(fig, 420, title=t["pca_title"], xaxis_title="PC1", yaxis_title="PC2",
               legend=dict(orientation="h", y=-0.2, title=None))
        st.plotly_chart(fig, width="stretch")
    st.markdown(f"[{t['links']} →]({REPO})")
