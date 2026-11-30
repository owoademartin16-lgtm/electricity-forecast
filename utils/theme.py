"""Visual system for the Electricity Forecast dashboard.

Clean white, deep petrol and copper. The same stylesheet is injected by
``theme.header()`` on every page so direct page URLs keep the full look.
"""

from __future__ import annotations

import html
import re

import streamlit as st

# ------------------------------------------------------------------ palette ---
BG = "#FFFFFF"
SURFACE = "#FFFFFF"
SURFACE_ALT = "#EAF0EC"
BORDER = "#D9DFD6"
BORDER_SOFT = "#E8ECE4"

INK = "#102F3A"
NAVY = "#102F3A"
NAVY_LIGHT = "#1C4450"
TITLE = "#102F3A"
SUBTITLE = "#3D555A"
MUTED = "#5F726F"
FAINT = "#8A9995"

COPPER = "#C46B32"
COPPER_BRIGHT = "#E39A4F"
COPPER_SOFT = "#F3DFC7"
TEAL = "#2E7D70"
TEAL_BRIGHT = "#57A592"
TEAL_SOFT = "#DCEBE4"
BLUE = "#3E7CA1"
BLUE_SOFT = "#DBE8F0"
ROSE = "#B4533B"
ROSE_BRIGHT = "#DB7555"
ROSE_SOFT = "#F4DED6"

ACCENT = COPPER
SECONDARY = TEAL
TERTIARY = BLUE
CREAM = BG

COPPER_SCALE = [
    [0.0, "#EAF0EC"],
    [0.4, "#F3DFC7"],
    [0.72, "#E39A4F"],
    [1.0, "#A95426"],
]
TEAL_SCALE = [
    [0.0, "#EAF0EC"],
    [0.45, "#9FC9BA"],
    [0.75, "#2E7D70"],
    [1.0, "#102F3A"],
]

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True, "displaylogo": False}

# --------------------------------------------------------------------- css ----
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root{
  --bg:#FFFFFF; --surface:#FFFFFF; --surface-alt:#EAF0EC; --sidebar:#F4F6F5;
  --border:#D9DFD6; --border-soft:#E8ECE4;
  --ink:#102F3A; --navy:#102F3A; --navy-light:#1C4450;
  --title:#102F3A; --subtitle:#3D555A;
  --muted:#5F726F; --faint:#8A9995;
  --copper:#C46B32; --copper-bright:#E39A4F; --copper-soft:#F3DFC7;
  --teal:#2E7D70; --teal-bright:#57A592; --teal-soft:#DCEBE4;
  --blue:#3E7CA1; --blue-soft:#DBE8F0;
  --rose:#B4533B; --rose-soft:#F4DED6;
  --serif:'Fraunces',Georgia,'Times New Roman',serif;
  --sans:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
  --mono:'IBM Plex Mono','SFMono-Regular',Menlo,monospace;
}

html, body, .stApp, [data-testid="stAppViewContainer"]{
  background-color:var(--bg) !important; color:var(--ink);
}
.stApp{
  background-image:none !important;
}
[data-testid="stHeader"]{ background:transparent !important; }
#MainMenu, footer, [data-testid="stDecoration"],
[data-testid="stAppDeployButton"], [data-testid="stToolbarActions"]{
  visibility:hidden !important; height:0 !important;
}
[data-testid="stToolbar"]{
  visibility:visible !important; height:0 !important;
  background:transparent !important;
}
.block-container{ padding-top:.85rem; padding-bottom:1.3rem; max-width:1380px; }
[data-testid="stVerticalBlock"]{ gap:.42rem !important; }
[data-testid="stSidebar"]{ width:306px !important; }

h1,h2,h3,h4{ font-family:var(--serif) !important; color:var(--title); }
p,li,label,span,div,input,button,textarea,td,th{ font-family:var(--sans); }
a{ color:var(--teal); }

/* sidebar */
[data-testid="stSidebar"]{
  background:var(--sidebar) !important;
  border-right:1px solid var(--border);
}
[data-testid="stSidebar"] .block-container{ padding-top:.8rem; }
[data-testid="stSidebarNav"]{ padding-top:.1rem; }
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a{
  border-radius:999px !important; padding:9px 14px !important;
  border:1px solid rgba(16,47,58,.35) !important;
  background-color:rgba(255,255,255,.72) !important;
  margin-bottom:3px;
  transition:background-color .15s ease, border-color .15s ease, transform .15s ease;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a,
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a span{
  color:var(--navy) !important; font-weight:700 !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover{
  background-color:rgba(227,154,79,.24) !important;
  border-color:rgba(196,107,50,.55) !important;
  transform:translateX(2px);
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"]{
  background-color:#C46B32 !important;
  background-image:linear-gradient(90deg, #C46B32, #E39A4F) !important;
  border-color:#9B4E21 !important;
  box-shadow:0 8px 16px -10px rgba(196,107,50,.9) !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] span{
  color:#FFF9F0 !important; font-weight:700 !important;
}
[data-testid="stSidebarNav"] span{ font-size:14px !important; }

/* white period slicer against the soft grey sidebar */
[data-testid="stSidebar"] .stSelectbox [role="group"]{
  background:#FFFFFF !important;
  border:1px solid rgba(16,47,58,.28) !important;
  border-radius:10px !important;
  box-shadow:0 1px 3px rgba(16,47,58,.08) !important;
}
[data-testid="stSidebar"] .stSelectbox [data-testid="stWidgetLabel"] p{
  color:#000000 !important;
  font-weight:700 !important;
  font-size:12px !important;
}
[data-testid="stSidebar"] .stSelectbox [role="combobox"],
[data-testid="stSidebar"] .stSelectbox button{
  color:#000000 !important;
}
[role="listbox"][aria-label="Period slicer"]{
  background:#FFFFFF !important;
  border:1px solid var(--border) !important;
  border-radius:10px !important;
  box-shadow:0 10px 24px -18px rgba(16,47,58,.45) !important;
}
[role="listbox"][aria-label="Period slicer"] [role="option"]{
  color:#000000 !important;
}
[role="listbox"][aria-label="Period slicer"] [role="option"][aria-selected="true"]{
  background:var(--copper-soft) !important;
  color:#8A4B1E !important;
}

/* side snapshot */
.ef-side-label{
  font-family:var(--mono); font-size:9.5px; letter-spacing:.16em;
  text-transform:uppercase; color:var(--copper); font-weight:700;
  margin:2px 0 8px;
}
.ef-side-stat{
  display:flex; align-items:center; justify-content:space-between;
  padding:7px 0; border-bottom:1px solid var(--border-soft);
  font-size:11.5px; color:var(--muted);
}
.ef-side-stat b{ font-family:var(--mono); font-size:13px; color:var(--navy); }
/* hero: flat text on white, no bordered box */
.ef-hero{
  position:relative; padding:10px 0 4px;
  background:transparent; border:0; box-shadow:none;
}
.ef-hero::before,.ef-hero::after{ display:none; }
.ef-hero-top,.ef-hero-main{ position:relative; z-index:1; }
.ef-hero-top{
  display:flex; align-items:center; justify-content:space-between;
  gap:12px; flex-wrap:wrap; margin-bottom:10px;
}
.ef-eyebrow,.ef-hero-meta{
  font-family:var(--mono); font-size:9px; letter-spacing:.14em;
  text-transform:uppercase; color:var(--muted); font-weight:600;
}
.ef-eyebrow{ display:flex; align-items:center; gap:7px; color:var(--copper); }
.ef-eyebrow .dot{
  width:7px; height:7px; border-radius:50%; background:var(--copper-bright);
  box-shadow:0 0 0 4px rgba(227,154,79,.14);
}
.ef-title{
  font-family:var(--serif); font-size:clamp(28px,3.2vw,42px);
  line-height:1.02; letter-spacing:-.015em; color:var(--title) !important;
  margin:0 0 4px;
}
.ef-title em{ color:var(--copper); font-style:normal; }
.ef-lede{
  margin:0; max-width:920px; font-size:12.5px; line-height:1.5;
  color:var(--subtitle);
}

/* compact KPI card beneath the hero */
.ef-mini-kpis{
  display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
  margin:8px 0 14px; background:var(--surface);
  border:1px solid var(--border); border-radius:10px; overflow:hidden;
}
.ef-mini-kpi{
  min-width:0; padding:9px 14px;
  border-right:1px solid var(--border-soft);
}
.ef-mini-kpi:last-child{ border-right:0; }
.ef-mini-value{
  display:block; font-family:var(--mono); font-size:15px; font-weight:700;
  color:var(--navy); line-height:1.25;
}
.ef-mini-label{
  display:block; margin-top:2px; font-size:10px;
  color:var(--muted); line-height:1.35;
}

/* sections, cards and notes */
.ef-section{ margin:14px 0 7px; }
.ef-kicker{
  font-family:var(--mono); font-size:9px; letter-spacing:.16em;
  text-transform:uppercase; color:var(--copper); font-weight:700;
  margin-bottom:3px;
}
.ef-section h3{ font-size:19px; margin:0 0 3px; }
.ef-section p{ margin:0; font-size:11.5px; color:var(--muted); line-height:1.5; }
.ef-kpis{
  display:grid; grid-template-columns:repeat(var(--cols),minmax(0,1fr));
  gap:10px; margin:12px 0 8px;
}
.ef-kpi{
  position:relative; overflow:hidden;
  background:var(--surface); border:1px solid var(--border);
  border-radius:15px; padding:13px 14px 12px;
  box-shadow:0 10px 24px -24px rgba(16,47,58,.8);
}
.ef-kpi::before{
  content:""; position:absolute; left:0; top:0; bottom:0; width:3px;
  background:var(--accent);
}
.ef-kpi-label{
  font-family:var(--mono); font-size:8.8px; letter-spacing:.12em;
  text-transform:uppercase; color:var(--muted); font-weight:600;
}
.ef-kpi-value{
  font-family:var(--serif); font-size:27px; line-height:1.1;
  color:var(--navy); font-weight:600; margin:4px 0 2px;
}
.ef-kpi-sub{ font-size:10px; color:var(--muted); line-height:1.4; }
.ef-chip{
  display:inline-block; padding:4px 10px; border-radius:999px;
  font-family:var(--mono); font-size:8.8px; letter-spacing:.1em;
  text-transform:uppercase; font-weight:700; margin-right:6px;
  border:1px solid var(--border); color:var(--navy); background:var(--surface);
}
.ef-chip.dark{ background:var(--navy); color:#FFF9F0; border-color:var(--navy); }
.ef-chip.yellow{ background:var(--copper-soft); color:#8A4B1E; border-color:rgba(196,107,50,.35); }
.ef-chip.teal{ background:var(--teal-soft); color:#1F5A50; border-color:rgba(46,125,112,.3); }
.ef-note{
  padding:10px 13px; border-radius:12px; border:1px solid var(--border);
  background:rgba(255,255,255,.62); color:var(--muted); font-size:11px;
  line-height:1.55; margin:10px 0;
}
.ef-footer{
  display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap;
  margin-top:16px; padding-top:10px; border-top:1px solid var(--border);
  font-size:10px; color:var(--muted);
}

/* the native Streamlit sidebar toggle stays visible in its default colour */

/* chart panels: visible 1px separator and 10px rounded corners */
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] [data-testid="stPlotlyChart"]){
  background:var(--bg) !important;
  border:1px solid var(--border) !important;
  border-radius:10px !important;
  overflow:hidden !important;
}

/* ML testing form */
[data-testid="stForm"] [data-testid="stColumn"]{
  background:transparent !important; border:0 !important;
  border-radius:0 !important; padding:0 4px !important; box-shadow:none !important;
}
.ef-form-head{
  font-family:var(--serif); font-size:24px; line-height:1;
  letter-spacing:.04em; text-transform:uppercase; color:var(--navy);
  margin-bottom:3px;
}
.ef-form-caption{ font-size:11.5px; color:var(--muted); margin:0 0 13px; line-height:1.5; }
[data-testid="stForm"] [data-testid="stWidgetLabel"] p{
  font-family:var(--mono) !important; font-size:10px !important;
  letter-spacing:.11em !important; text-transform:uppercase !important;
  color:#8A4B1E !important; font-weight:700 !important;
}
[data-testid="stForm"] [data-testid="stNumberInputContainer"],
[data-testid="stForm"] .stSelectbox [role="group"]{
  background:#FBF8F1 !important;
  border:1.5px solid rgba(16,47,58,.28) !important;
  border-radius:11px !important;
  box-shadow:inset 0 1px 2px rgba(16,47,58,.05) !important;
  overflow:hidden !important;
}
[data-testid="stForm"] .stNumberInput input{
  background:transparent !important; border:0 !important;
  border-radius:0 !important; box-shadow:none !important; color:var(--navy) !important;
}
[data-testid="stForm"] [data-testid="stNumberInputContainer"] > div{
  background:linear-gradient(180deg, #F3DFC7, #E9BE8B) !important;
  border-left:1px solid rgba(196,107,50,.35) !important;
  border-radius:0 10px 10px 0 !important;
}
[data-testid="stForm"] [data-testid="stNumberInputStepDown"],
[data-testid="stForm"] [data-testid="stNumberInputStepUp"],
[data-testid="stForm"] .stSelectbox button{
  color:#8A4B1E !important; background:transparent !important;
  border-radius:7px !important;
  transition:background .15s ease, color .15s ease !important;
}
[data-testid="stForm"] [data-testid="stNumberInputStepDown"]:hover,
[data-testid="stForm"] [data-testid="stNumberInputStepUp"]:hover{
  background:rgba(196,107,50,.22) !important; color:#6E3B16 !important;
}
[data-testid="stForm"] [data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stForm"] .stSelectbox [role="group"]:focus-within{
  border-color:#C46B32 !important;
  box-shadow:0 0 0 3px rgba(196,107,50,.16) !important;
}
[data-testid="stForm"] button[data-testid*="FormSubmit"]{
  border-radius:999px !important;
  border:1.5px solid #C46B32 !important;
  background:#FFF9F0 !important; color:#8A4B1E !important;
  font-family:var(--mono) !important; font-size:10.5px !important;
  font-weight:700 !important; letter-spacing:.12em !important;
  padding:9px 16px !important;
  box-shadow:none !important;
  transition:background .18s ease, color .18s ease, border-color .18s ease !important;
}
[data-testid="stForm"] button[data-testid*="FormSubmit"]:hover{
  background:linear-gradient(90deg,#C46B32,#E39A4F) !important;
  color:#FFF9F0 !important; border-color:#9B4E21 !important;
  box-shadow:none !important;
}

/* result and guidance */
.ef-empty{
  margin-top:14px; padding:28px 18px; text-align:center;
  border:1px dashed rgba(196,107,50,.38); border-radius:15px;
  background:rgba(255,253,248,.6);
}
.ef-empty-mark{ font-family:var(--serif); font-size:38px; line-height:1; color:var(--copper); }
.ef-empty-head{ font-family:var(--serif); font-size:22px; color:var(--navy); margin:6px 0 3px; }
.ef-empty-copy{ margin:0 auto; max-width:430px; font-size:12px; color:var(--muted); line-height:1.55; }
.ef-result{
  position:relative; overflow:hidden; margin:14px 0 4px;
  padding:22px 24px 18px; border-radius:18px; color:#FFF9F0;
  background:linear-gradient(118deg,#102F3A,#1C4E55 62%,#2E7D70);
  border:1px solid rgba(16,47,58,.4);
  box-shadow:0 18px 34px -26px rgba(16,47,58,.85);
}
.ef-result::after{
  content:""; position:absolute; right:-60px; top:-70px; width:220px; height:220px;
  border-radius:50%; background:radial-gradient(circle, rgba(243,223,199,.18), transparent 68%);
}
.ef-result.warm{ background:linear-gradient(118deg,#8A4524,#C46B32 62%,#E39A4F); }
.ef-result-top,.ef-result-meta,.ef-result-foot{ position:relative; z-index:1; }
.ef-result-top{ display:flex; align-items:center; justify-content:space-between; gap:14px; flex-wrap:wrap; }
.ef-kicker{
  font-family:var(--mono); font-size:9.5px; letter-spacing:.16em;
  text-transform:uppercase; color:rgba(255,249,240,.72); font-weight:700;
}
.ef-badge{
  font-family:var(--mono); font-size:10px; letter-spacing:.14em; text-transform:uppercase;
  padding:6px 12px; border-radius:999px; font-weight:700;
  border:1px solid rgba(255,249,240,.38); background:rgba(255,249,240,.12);
}
.ef-score{
  position:relative; z-index:1; font-family:var(--serif);
  font-size:clamp(48px,6vw,70px); line-height:.94; font-weight:600;
  color:#F3DFC7; margin:15px 0 2px;
}
.ef-result.warm .ef-score{ color:#FFE3D3; }
.ef-score-caption{
  position:relative; z-index:1; font-family:var(--mono); font-size:11px;
  letter-spacing:.06em; color:rgba(255,249,240,.78);
}
.ef-result-meta{
  display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px;
  margin-top:17px; padding-top:13px; border-top:1px solid rgba(255,249,240,.2);
}
.ef-result-meta span{
  display:block; font-family:var(--mono); font-size:8.8px; letter-spacing:.1em;
  text-transform:uppercase; color:rgba(255,249,240,.66); margin-bottom:4px;
}
.ef-result-meta b{ font-size:13px; color:#FFF9F0; }
.ef-result-foot{ margin-top:11px; font-size:10px; color:rgba(255,249,240,.62); }
.ef-advice{
  margin-top:12px; padding:16px 18px; border-radius:15px;
  background:var(--surface); border:1px solid var(--border);
  border-left:4px solid var(--copper);
}
.ef-advice.high{ border-left-color:var(--rose); }
.ef-advice.low{ border-left-color:var(--teal); }
.ef-advice-top{
  display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap;
}
.ef-advice-kicker{
  font-family:var(--mono); font-size:9px; letter-spacing:.14em;
  text-transform:uppercase; color:var(--copper); font-weight:700;
}
.ef-advice h4{ font-size:18px; margin:5px 0 8px; }
.ef-flags{ display:flex; gap:6px; flex-wrap:wrap; }
.ef-flag{
  padding:4px 9px; border-radius:999px; font-size:9.5px;
  background:var(--rose-soft); color:#873223; border:1px solid rgba(180,83,59,.28);
}
.ef-advice ul{ margin:8px 0 0; padding-left:18px; }
.ef-advice li{ font-size:11.5px; line-height:1.6; color:var(--subtitle); margin-bottom:3px; }
.ef-caveat{
  margin-top:10px; padding-top:9px; border-top:1px solid var(--border-soft);
  font-size:10px; color:var(--muted);
}
@media (max-width:620px){
  .ef-result-meta{ grid-template-columns:1fr; }
  .ef-kpis{ grid-template-columns:1fr !important; }
}
</style>
"""


def inject() -> None:
    """Inject the shared stylesheet once per page render."""
    st.html(CSS)


def header(
    title: str,
    lede: str,
    *,
    eyebrow: str = "ELECTRICITY FORECAST · DEMAND AND PRICE",
    meta: str = "",
    pills: list[str] | None = None,
    snapshot_rows: list[tuple[str, str]] | None = None,
) -> None:
    """Render the shared hero and its compact KPI card."""
    inject()
    kpi_cells = []
    for pill in pills or []:
        match = re.match(r"\s*<b>(.*?)</b>\s*(.*)", pill, flags=re.DOTALL)
        if match:
            value, label = match.group(1), match.group(2)
            kpi_cells.append(
                '<div class="ef-mini-kpi">'
                f'<span class="ef-mini-value">{html.escape(value)}</span>'
                f'<span class="ef-mini-label">{html.escape(label)}</span>'
                "</div>"
            )
        else:
            kpi_cells.append(
                '<div class="ef-mini-kpi">'
                f'<span class="ef-mini-value">{html.escape(pill)}</span>'
                "</div>"
            )
    meta_html = (
        f'<span class="ef-hero-meta">{html.escape(meta)}</span>' if meta else ""
    )
    st.html(
        f"""
        <div class="ef-hero">
          <div class="ef-hero-top">
            <span class="ef-eyebrow"><span class="dot"></span>{html.escape(eyebrow)}</span>
            {meta_html}
          </div>
          <div class="ef-hero-main">
            <h1 class="ef-title">{title}</h1>
            <p class="ef-lede">{lede}</p>
          </div>
        </div>
        """
    )
    if kpi_cells:
        st.html('<div class="ef-mini-kpis">' + "".join(kpi_cells) + "</div>")
    sidebar_card(snapshot_rows or [])


def sidebar_card(rows: list[tuple[str, str]]) -> None:
    """Render the dataset card beneath the native navigation links."""
    body = "".join(
        f'<div class="ef-side-stat"><span>{html.escape(label)}</span><b>{html.escape(str(value))}</b></div>'
        for label, value in rows
    )
    with st.sidebar:
        st.divider()
        st.html('<div class="ef-side-label">Snapshot</div>')
        st.html(
            f"""
            {body}
            """
        )


def section(title: str, description: str = "", kicker: str = "") -> None:
    st.html(
        f"""
        <div class="ef-section">
          <div class="ef-kicker">{html.escape(kicker)}</div>
          <h3>{title}</h3>
          <p>{description}</p>
        </div>
        """
    )


def kpis(items: list[dict], columns: int | None = None) -> None:
    """Render a responsive KPI grid."""
    cols = columns or len(items)
    cards = []
    for item in items:
        cards.append(
            f"""
            <div class="ef-kpi" style="--accent:{item.get('accent', COPPER)}">
              <div class="ef-kpi-label">{html.escape(str(item['label']))}</div>
              <div class="ef-kpi-value">{item['value']}</div>
              <div class="ef-kpi-sub">{item.get('sub', '')}</div>
            </div>
            """
        )
    st.html(
        f'<div class="ef-kpis" style="--cols:{cols}">' + "".join(cards) + "</div>"
    )


def chips(items: list[tuple[str, str]]) -> str:
    return "".join(
        f'<span class="ef-chip {tone}">{html.escape(text)}</span>' for text, tone in items
    )


def note(text: str) -> None:
    st.html(f'<div class="ef-note">{text}</div>')


def chart_panel(fig, height: int = 300) -> None:
    """Render a Plotly figure in the shared 1px, 10px-radius panel."""
    with st.container(border=True, height=height + 22):
        st.plotly_chart(fig, config=PLOTLY_CONFIG, use_container_width=True)


def footer(text: str = "Electricity demand and price analytics") -> None:
    st.html(
        f"""
        <div class="ef-footer">
          <span>{html.escape(text)}</span>
          <span>Model outputs are estimates, not guarantees</span>
        </div>
        """
    )
