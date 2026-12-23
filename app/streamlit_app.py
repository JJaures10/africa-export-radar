"""Africa Export Radar — dashboard of the research project (НИРС).

One story: which groups of African countries exist, and what Russia can sell to each.
Shows the validated results of steps 3–11 (UN Comtrade + World Bank, 2019–2023).
Data files are prepared by scripts/step12_dashboard_data.py.

Run: streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dashboard"
REPO = "https://github.com/JJaures10/africa-export-radar"
COLOR = {1: "#f59e0b", 2: "#2563eb", 3: "#10b981"}
FAMILIES = ["cereals", "fats_oils", "food_other", "fuels", "fertilizers", "pharma", "chemicals",
            "plastics_rubber", "wood_paper", "textiles", "iron_steel", "metals_minerals",
            "machinery", "vehicles", "other"]
FIT_MIN = 0.5          # a product is a priority for a group from this fit score
PLOT_CONFIG = {"displayModeBar": False}

GROUPS = {
    1: {"ru": "Развивающиеся аграрные рынки", "en": "Developing agrarian markets", "s_ru": "Аграрные рынки", "s_en": "Agrarian markets",
        "d_ru": "Западная и Восточная Африка, Сахель. Низкий доход, большое население, удобрений импортируют вдвое больше среднего.",
        "d_en": "West and East Africa, Sahel. Low income, large population, twice the average share of fertilizers."},
    2: {"ru": "Диверсифицированные экономики", "en": "Diversified middle-income economies", "s_ru": "Диверсифицированные", "s_en": "Diversified",
        "d_ru": "Южная Африка, Магриб, Египет, нефтедобывающие страны. Средний доход, в импорте преобладают машины и готовые изделия.",
        "d_en": "Southern Africa, Maghreb, Egypt, oil producers. Middle income, imports dominated by machinery and manufactures."},
    3: {"ru": "Малые островные и портовые государства", "en": "Small island and port states", "s_ru": "Островные и портовые", "s_en": "Island and port",
        "d_ru": "Кабо-Верде, Коморы, Сейшелы, Джибути и др. Много продовольствия и масел, удобрения почти не нужны.",
        "d_en": "Cabo Verde, Comoros, Seychelles, Djibouti… Mostly food and oils, almost no fertilizers."},
}

T = {
    "ru": {
        "title": "Экспортные возможности России в Африке",
        "k_countries": "стран Африки в анализе", "k_share": "доля России в импорте Африки",
        "k_best": "главная возможность", "k_best_note": "для развивающихся аграрных рынков",
        "tab_map": "Карта", "tab_groups": "Кластеры", "tab_russia": "Возможности России",
        "pick_country": "Страна", "gdp": "ВВП на душу", "pop": "Население", "imports": "Импорт",
        "ru_share": "Доля России", "per_year": "в год", "mln": "млн", "bn": "млрд $",
        "na": "н/д", "suppliers": "Главные поставщики", "stands_out": "Импортирует больше среднего",
        "mirror": "Оценка по данным стран-партнёров", "uncertain": "отнесение неуверенное",
        "map_note": "Бледный цвет — оценка по данным стран-партнёров.",
        "islands": "Не видны на карте",
        "countries": "стран", "priorities": "Что предложить",
        "hold": "По зерну, стали и лесу Россия уже сильна: задача — удержать позиции.",
        "untapped": "потенциал", "details": "Состав и профиль",
        "profile": "Во сколько раз больше или меньше, чем в типичной стране Африки",
        "heat_title": "Соответствие товара кластеру",
        "heat_note": "Учитывает три условия: кластеру нужен товар, Россия конкурентоспособна, на рынке есть свободное место. "
                     "Пусто — хотя бы одно условие не выполнено.",
        "rca_title": "Где Россия сильна в мире",
        "rca_note": "Индекс RCA > 1. По машинам, транспорту, фармацевтике и текстилю преимущества нет.",
        "summary": "Выводы",
        "sum": ["**Развивающиеся аграрные рынки** — удобрения, топливо и растительные масла.",
                "**Диверсифицированные экономики** — топливо (≈ 4 млрд $ в год); по зерну, стали и лесу — удерживать позиции.",
                "**Малые островные государства** — ниша: Россия почти отсутствует, но рынок очень мал.",
                "По **зерну** Россия уже вдвое сильнее в Африке, чем в мире."],
        "about": "О методе и данных",
        "about_text": "Импорт 54 стран по 15 товарным группам, средние за 2019–2023 гг. (UN Comtrade), ВВП и население (Всемирный банк). "
                      "Для 11 стран без собственных данных — зеркальная статистика с поправкой. "
                      "Кластеризация: преобразование CLR и метод k-средних, k = 3. "
                      "Возможности России: индекс RCA, присутствие России на рынке и интегральная оценка соответствия. "
                      "Кластеры — типовые профили, а не жёсткие границы; цены, логистика и санкции не учитываются.",
        "source": "Код, данные и журнал исследования на GitHub",
    },
    "en": {
        "title": "Russia's export opportunities in Africa",
        "k_countries": "African countries analysed", "k_share": "Russia's share of Africa's imports",
        "k_best": "top opportunity", "k_best_note": "for developing agrarian markets",
        "tab_map": "Map", "tab_groups": "Clusters", "tab_russia": "Russia's opportunities",
        "pick_country": "Country", "gdp": "GDP per capita", "pop": "Population", "imports": "Imports",
        "ru_share": "Russia's share", "per_year": "per year", "mln": "M", "bn": "bn $",
        "na": "n/a", "suppliers": "Main suppliers", "stands_out": "Imports more than average",
        "mirror": "Estimated from partner countries' data", "uncertain": "uncertain attachment",
        "map_note": "Pale colour: estimated from partner countries' data.",
        "islands": "Not visible on the map",
        "countries": "countries", "priorities": "What to offer",
        "hold": "Russia is already strong in cereals, steel and wood: the goal is to hold positions.",
        "untapped": "potential", "details": "Members and profile",
        "profile": "How many times more or less than a typical African country",
        "heat_title": "How well each product fits each cluster",
        "heat_note": "Combines three conditions: the cluster needs the product, Russia is competitive, there is room in the market. "
                     "Empty = at least one condition fails.",
        "rca_title": "Where Russia is strong worldwide",
        "rca_note": "RCA index > 1. No advantage in machinery, vehicles, pharma or textiles.",
        "summary": "Takeaways",
        "sum": ["**Developing agrarian markets** — fertilizers, fuels and vegetable oils.",
                "**Diversified economies** — fuels (≈ 4 bn $ a year); hold positions in cereals, steel and wood.",
                "**Small island states** — a niche: Russia is almost absent, but the market is very small.",
                "In **cereals**, Russia is already twice as strong in Africa as in the world."],
        "about": "About the method and data",
        "about_text": "Imports of 54 countries in 15 product families, 2019–2023 averages (UN Comtrade); GDP and population (World Bank). "
                      "For 11 countries without their own data, bias-corrected mirror data. "
                      "Clustering: CLR transformation and k-means, k = 3. "
                      "Russia's opportunities: RCA index, Russia's presence in each market and a combined fit score. "
                      "Clusters are typical profiles, not sharp borders; prices, logistics and sanctions are not taken into account.",
        "source": "Code, data and research log on GitHub",
    },
}

st.set_page_config(page_title="Africa Export Radar", layout="wide", initial_sidebar_state="collapsed")
st.markdown(
    """<style>
    header[data-testid="stHeader"] {background: transparent;}
    .block-container {padding-top: 2.2rem; max-width: 1200px;}
    h1 {font-weight: 650; letter-spacing: -0.02em; font-size: 2rem !important; margin-bottom: 0;}
    .kpis {display:flex; gap:1rem; margin: 1.2rem 0 1.6rem 0;}
    .kpi {flex:1; background:#f6f7f9; border-radius:10px; padding:.9rem 1.1rem;}
    .kpi .v {font-size:1.65rem; font-weight:650; color:#1f2937; line-height:1.2;}
    .kpi .l {font-size:.85rem; color:#6b7280;}
    .card {border:1px solid #e5e7eb; border-radius:10px; padding:1.1rem 1.2rem; min-height:350px; background:white; overflow:hidden;}
    .card .bar {height:4px; margin:-1.1rem -1.2rem .9rem -1.2rem;}
    .card h4 {margin:0 0 .2rem 0; font-size:1.05rem; font-weight:650; padding:0;}
    .card .meta {color:#6b7280; font-size:.85rem; margin-bottom:.6rem;}
    .card .desc {font-size:.9rem; color:#374151; margin-bottom:.8rem;}
    .card .lbl {font-size:.75rem; text-transform:uppercase; letter-spacing:.05em; color:#9ca3af; margin-bottom:.3rem;}
    .card .item {font-size:.92rem; padding:.15rem 0;}
    .card .item span {color:#6b7280; font-size:.82rem;}
    .stats {display:grid; grid-template-columns:1fr 1fr; gap:.8rem 1rem; margin:.8rem 0;}
    .stats .v {font-size:1.2rem; font-weight:600;}
    .stats .l {font-size:.8rem; color:#6b7280;}
    .tag {display:inline-block; padding:.12rem .55rem; border-radius:6px; font-size:.82rem; color:white; margin:.1rem .15rem .1rem 0;}
    .note {font-size:.82rem; color:#6b7280;}
    .stTabs [data-baseweb="tab"] {font-size:1rem; padding: .4rem .2rem;}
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
        "families": read("families", index_col="family"),
        "fit": read("fit"),
        "geo": json.loads((ROOT / "assets" / "africa.geojson").read_text()),
    }


D = load()
C, G, PROF, FAM, FIT = D["countries"], D["groups"], D["profiles"], D["families"], D["fit"]

# ---------------- header ----------------
head, switch = st.columns([5, 1], vertical_alignment="bottom")
with switch:
    lang = st.segmented_control("lang", ["ru", "en"], default="ru", key="lang", label_visibility="collapsed",
                                format_func=lambda x: {"ru": "RU", "en": "EN"}[x]) or "ru"
t = T[lang]
fname = FAM[f"name_{lang}"].to_dict()
cname = f"name_{lang}"
head.title(t["title"])


def num(x: float, digits: int = 1) -> str:
    s = f"{x:,.{digits}f}".replace(",", " ")
    return s.replace(".", ",") if lang == "ru" else s


def pct(x: float) -> str:
    return t["na"] if pd.isna(x) else num(100 * x, 1) + " %"


def rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def tag(text: str, g: int, pale: bool = False) -> str:
    return f"<span class='tag' style='background:{rgba(COLOR[g], .5 if pale else 1)}'>{text}</span>"


def clean(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(height=height, margin=dict(l=0, r=10, t=10, b=0), font=dict(size=12, color="#374151"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                      hoverlabel=dict(bgcolor="white", font_size=12))
    return fig


ru_total = FAM["russia_sales_bn_usd"].sum() / FAM["imports_bn_usd"].sum()
best = FIT[FIT.cluster == 1].sort_values("fit_score", ascending=False).iloc[0]
st.markdown(
    f"""<div class='kpis'>
    <div class='kpi'><div class='v'>{len(C)}</div><div class='l'>{t['k_countries']}</div></div>
    <div class='kpi'><div class='v'>{pct(ru_total)}</div><div class='l'>{t['k_share']}</div></div>
    <div class='kpi'><div class='v'>{fname[best.family]}</div><div class='l'>{t['k_best']} {t['k_best_note']}</div></div>
    </div>""",
    unsafe_allow_html=True,
)

tab_map, tab_groups, tab_russia = st.tabs([t["tab_map"], t["tab_groups"], t["tab_russia"]])


# ---------------- map ----------------
def _rings(geom: dict) -> list:
    return [geom["coordinates"][0]] if geom["type"] == "Polygon" else [p[0] for p in geom["coordinates"]]


def africa_map(selected: str) -> go.Figure:
    """Drawn from our own GeoJSON: no map tiles or external service needed."""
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
        fig.add_scatter(x=xs, y=ys, fill="toself", mode="lines", hoveron="fills",
                        fillcolor=rgba(COLOR[g], 0.45 if r.source == "mirror" else 0.95),
                        line=dict(color="#1f2937" if iso == selected else "white", width=2 if iso == selected else 0.7),
                        text=f"<b>{r[cname]}</b><br>{GROUPS[g][lang]}", hoverinfo="text")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)
    clean(fig, 560).update_layout(dragmode=False, margin=dict(l=0, r=0, t=0, b=0))
    return fig


with tab_map:
    left, right = st.columns([3, 2], gap="large")
    with right:
        order = C.sort_values(cname).index.tolist()
        iso = st.selectbox(t["pick_country"], order, index=order.index("BEN"),
                           format_func=lambda i: C.loc[i, cname], key="country")
        r = C.loc[iso]
        g = int(r.cluster)
        mirror = r.source == "mirror"
        note = t["mirror"] + (f", {t['uncertain']}" if r.uncertain is True else "") if mirror else ""
        x = pd.Series({f: r[f"share_{f}"] / C[f"share_{f}"].mean() for f in FAMILIES}).nlargest(3)
        html = (
            f"{tag(GROUPS[g][lang], g, mirror)}"
            f"<div class='stats'>"
            f"<div><div class='v'>{num(r.gdp_per_capita, 0)} $</div><div class='l'>{t['gdp']}</div></div>"
            f"<div><div class='v'>{num(r.population_m)} {t['mln']}</div><div class='l'>{t['pop']}</div></div>"
            f"<div><div class='v'>{num(r.imports_bn_usd)} {t['bn']}</div><div class='l'>{t['imports']} {t['per_year']}</div></div>"
            f"<div><div class='v'>{pct(r.russia_share)}</div><div class='l'>{t['ru_share']}</div></div>"
            f"</div>"
            f"<div class='note' style='margin-bottom:.2rem'>{t['stands_out']}</div>"
            f"<div style='margin-bottom:.8rem'>{' · '.join(f'{fname[f]} ×{num(v, 1)}' for f, v in x.items())}</div>"
        )
        if isinstance(r[f"top_suppliers_{lang}"], str):
            html += (f"<div class='note' style='margin-bottom:.2rem'>{t['suppliers']}</div>"
                     f"<div style='margin-bottom:.8rem'>{r[f'top_suppliers_{lang}']}</div>")
        if note:
            html += f"<div class='note'>{note}</div>"
        st.markdown(html, unsafe_allow_html=True)
    with left:
        st.plotly_chart(africa_map(iso), width="stretch", config=PLOT_CONFIG)
        drawn = {f["id"] for f in D["geo"]["features"]}
        isl = C[~C.index.isin(drawn)]
        st.markdown(
            "".join(tag(GROUPS[k][lang], k) for k in COLOR)
            + f"<div class='note' style='margin-top:.4rem'>{t['map_note']} {t['islands']}: "
            + ", ".join(isl[cname]) + ".</div>",
            unsafe_allow_html=True)

# ---------------- clusters ----------------
with tab_groups:
    cols = st.columns(3, gap="medium")
    for g, col in zip(COLOR, cols):
        row = G.loc[g]
        rec = FIT[(FIT.cluster == g) & (FIT.fit_score >= FIT_MIN) & (FIT.untapped_bn_usd >= 0.01)].sort_values("fit_score", ascending=False)
        items = "".join(
            f"<div class='item'>{fname[x.family]} <span style='white-space:nowrap'>· {t['untapped']} ≈ "
            f"{num(x.untapped_bn_usd, 1 if x.untapped_bn_usd >= 1 else 2)} {t['bn']}</span></div>"
            for _, x in rec.iterrows())
        if g == 2:
            items += f"<div class='note' style='margin-top:.4rem'>{t['hold']}</div>"
        col.markdown(
            f"<div class='card'><div class='bar' style='background:{COLOR[g]}'></div>"
            f"<h4>{GROUPS[g][lang]}</h4>"
            f"<div class='meta'>{int(row.n_countries)} {t['countries']} · {num(row.population_m, 0)} {t['mln']} · "
            f"{num(row.imports_bn_usd, 0)} {t['bn']} {t['per_year']}</div>"
            f"<div class='desc'>{GROUPS[g][f'd_{lang}']}</div>"
            f"<div class='lbl'>{t['priorities']}</div>{items}</div>",
            unsafe_allow_html=True)

    st.write("")
    for g in COLOR:
        with st.expander(f"{t['details']}: {GROUPS[g][lang]}"):
            a, b = st.columns([2, 3], gap="large")
            members = C[C.cluster == g].sort_values("imports_bn_usd", ascending=False)
            a.markdown("".join(tag(m[cname], g, m.source == "mirror") for _, m in members.iterrows()),
                       unsafe_allow_html=True)
            p = PROF.loc[g].rename(fname)
            p = p[(p >= 1.2) | (p <= 0.8)].sort_values()
            fig = go.Figure(go.Bar(y=p.index, x=np.log2(p.values), orientation="h",
                                   marker_color=[COLOR[g] if v >= 1 else "#d1d5db" for v in p.values],
                                   text=[f"×{num(v, 1)}" for v in p.values], textposition="outside",
                                   hoverinfo="skip"))
            fig.update_xaxes(visible=False, range=[-3.6, 2.2])
            b.caption(t["profile"])
            b.plotly_chart(clean(fig, 40 + 28 * len(p)), width="stretch", config=PLOT_CONFIG)

# ---------------- Russia ----------------
with tab_russia:
    strong = FAM[FAM.rca > 1].sort_values("rca", ascending=False)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown(f"**{t['heat_title']}**")
        h = FIT.pivot(index="family", columns="cluster", values="fit_score").loc[strong.index]
        z = h.where(h > 0)
        fig = go.Figure(go.Heatmap(
            z=z.values, x=[GROUPS[k][f"s_{lang}"] for k in h.columns], y=[fname[f] for f in h.index],
            colorscale=[[0, "#eef2f7"], [1, "#334155"]], zmin=0, zmax=1, showscale=False, xgap=3, ygap=3,
            text=[[num(v, 2) if v > 0 else "" for v in rw] for rw in h.values], texttemplate="%{text}",
            hoverinfo="skip"))
        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(side="top", tickfont=dict(size=12), tickangle=0, showgrid=False)
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(clean(fig, 340), width="stretch", config=PLOT_CONFIG)
        st.markdown(f"<div class='note'>{t['heat_note']}</div>", unsafe_allow_html=True)
    with right:
        st.markdown(f"**{t['rca_title']}**")
        s = strong.sort_values("rca")
        fig = go.Figure(go.Bar(y=s[f"name_{lang}"], x=s.rca, orientation="h", marker_color="#94a3b8",
                               text=[num(v, 1) for v in s.rca], textposition="outside", hoverinfo="skip"))
        fig.update_xaxes(visible=False, range=[0, s.rca.max() * 1.18])
        st.plotly_chart(clean(fig, 300), width="stretch", config=PLOT_CONFIG)
        st.markdown(f"<div class='note'>{t['rca_note']}</div>", unsafe_allow_html=True)

    st.write("")
    st.markdown(f"**{t['summary']}**")
    st.markdown("\n".join(f"- {line}" for line in t["sum"]))

# ---------------- footer ----------------
st.write("")
with st.expander(t["about"]):
    st.markdown(t["about_text"])
    st.markdown(f"[{t['source']}]({REPO})")
