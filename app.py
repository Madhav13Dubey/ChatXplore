import html as _html

import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt

st.set_page_config(page_title="ChatDetective", page_icon="💬", layout="wide", initial_sidebar_state="collapsed")

# ---------- Design tokens: one palette per mode ----------
THEMES = {
    "light": dict(bg="#f6f7f9", surface="#ffffff", surface2="#f8f9fb", border="#e4e7ec", border2="#c4cad4",
                  text="#101828", muted="#667085", accent="#2b4a8b", fill="#2b4a8b", fill_hover="#223c72",
                  grid="#eef0f3", hover="#f3f6fb", shadow="rgba(16,24,40,.07)", dot="128,138,155", dot_hot="43,74,139",
                  series=["#2b4a8b", "#3c8d93", "#b9822f", "#a8506a", "#4d8a5f"],
                  heat="Blues", cloud="ocean"),
    "dark": dict(bg="#0d1117", surface="#161b22", surface2="#1c2230", border="#2a313c", border2="#3a4452",
                 text="#e6edf3", muted="#8b949e", accent="#7b9be6", fill="#3f66c4", fill_hover="#4f78d8",
                 grid="#232a35", hover="#1d2431", shadow="rgba(0,0,0,.45)", dot="139,148,158", dot_hot="123,155,230",
                 series=["#7b9be6", "#4fb3b9", "#d9a441", "#d06f8a", "#6fb386"],
                 heat="mako", cloud="summer"),
}

if "dark" not in st.session_state:
    try:
        st.session_state["dark"] = st.context.theme.type == "dark"
    except Exception:
        st.session_state["dark"] = False
MODE = "dark" if st.session_state["dark"] else "light"
T = THEMES[MODE]
BG, SURFACE, BORDER, TEXT, MUTED, ACCENT, SERIES = T["bg"], T["surface"], T["border"], T["text"], T["muted"], T["accent"], T["series"]

ROOT = ":root{" + ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in T.items() if isinstance(v, str)) + ";--radius:10px}"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
@property --n { syntax: '<integer>'; initial-value: 0; inherits: true; }
""" + ROOT + """
html, body, .stApp, [class*="css"] { font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }
.stApp { background: var(--bg); color: var(--text) !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"], .main { background: transparent !important; position: relative; z-index: 1; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { padding: 0 2.5rem 3rem; max-width: 1180px; }
.stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp td, .stApp th,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"] { color: inherit; }
.stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * { color: var(--muted) !important; opacity: 1 !important; }

/* top bar */
.topbar { display:flex; align-items:center; gap:.6rem; padding: 1.1rem 0 .9rem; }
.logo { display:flex; align-items:center; gap:.6rem; font-weight:700; font-size:1.05rem; letter-spacing:-.01em; color: var(--text); }
.logo i { width:26px; height:26px; border-radius:7px; background: var(--fill); display:inline-flex; align-items:center;
  justify-content:center; color:#fff; font-style:normal; font-size:.8rem; font-weight:700; }
.tag { font-size:.75rem; color: var(--muted); border:1px solid var(--border); background: var(--surface);
  padding:.25rem .65rem; border-radius:999px; margin-left:auto; }
.tag b { display:inline-block; width:7px; height:7px; border-radius:50%; background:#4d8a5f; margin-right:.4rem; }
.rule { border-bottom: 1px solid var(--border); margin-bottom: 1.8rem; }

/* type scale */
h1, h2, h3 { letter-spacing: -.02em; }
.hero-title { font-size: 2.6rem; font-weight: 700; line-height: 1.12; margin: .2rem 0 .9rem; letter-spacing:-.03em; color: var(--text); }
.hero-title .w { display:inline-block; margin-right:.25em; animation: wordIn .8s cubic-bezier(.2,.8,.2,1) both; animation-delay: calc(var(--i) * 90ms + .1s); }
.shine { background: linear-gradient(100deg, var(--accent) 40%, var(--text) 50%, var(--accent) 60%); background-size: 250% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent !important; animation: wordIn .8s cubic-bezier(.2,.8,.2,1) both, sheen 4s linear infinite; }
@keyframes wordIn { from { opacity:0; transform: translateY(16px); filter: blur(8px); } }
@keyframes sheen { from { background-position: 150% 0; } to { background-position: -100% 0; } }
.page-title { font-size: 1.6rem; font-weight: 700; line-height: 1.25; margin: 0; color: var(--text); }
.page-sub { color: var(--muted) !important; font-size: .95rem; line-height: 1.6; margin: .35rem 0 1.4rem; max-width: 56ch; }
.section-title { font-size: 1.05rem; font-weight: 600; margin: 1.2rem 0 .15rem; color: var(--text); }
.section-sub { color: var(--muted) !important; font-size: .85rem; margin: 0 0 .8rem; }
.eyebrow { color: var(--accent) !important; font-size: .75rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; animation: fadeUp .6s both; }
.group { font-size: 1.25rem; font-weight: 700; margin: 2.2rem 0 .4rem; padding-bottom: .5rem; border-bottom: 1px solid var(--border); color: var(--text); }
.fade { animation: fadeUp .7s both; }
@keyframes fadeUp { from { opacity:0; transform: translateY(14px); } }

/* surfaces */
[data-testid="stVerticalBlockBorderWrapper"] { background: var(--surface); border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important; box-shadow: 0 1px 2px var(--shadow); }

/* spotlight (mouse position set by script) */
.kpi, .steps li, .caps li, .mini div { position: relative; overflow: hidden; }
.kpi::after, .steps li::after, .caps li::after, .mini div::after { content:""; position:absolute; inset:0; pointer-events:none; opacity:0; transition: opacity .25s;
  background: radial-gradient(160px circle at var(--mx,50%) var(--my,50%), color-mix(in srgb, var(--accent) 16%, transparent), transparent 70%); }
.kpi:hover::after, .steps li:hover::after, .caps li:hover::after, .mini div:hover::after { opacity:1; }

/* hero preview */
.preview { background: var(--surface); border:1px solid var(--border); border-radius: 14px; box-shadow: 0 10px 30px var(--shadow);
  overflow:hidden; animation: fadeUp .8s .2s both; }
.preview .bar { display:flex; align-items:center; gap:.4rem; padding:.6rem .9rem; border-bottom:1px solid var(--border); background: var(--surface2); }
.preview .bar span { width:9px; height:9px; border-radius:50%; background: var(--border2); }
.preview .bar small { margin-left:auto; color: var(--muted); font-size:.7rem; }
.preview .body { padding: 1rem; }
.mini { display:grid; grid-template-columns: repeat(4,1fr); gap:.6rem; margin-bottom: .9rem; }
.mini div { border:1px solid var(--border); border-top:3px solid var(--c); border-radius:8px; padding:.5rem .6rem; background: var(--surface); animation: fadeUp .6s both; animation-delay: calc(.5s + var(--d) * 100ms); }
.mini small { display:block; color: var(--muted); font-size:.65rem; }
.mini b { font-size:1.05rem; font-variant-numeric: tabular-nums; color: var(--text); }
.preview svg { width:100%; height:auto; display:block; }
.grid-l { stroke: var(--grid); }
.pline { stroke-dasharray: 700; animation: draw 1.8s .9s ease-out both; }
@keyframes draw { from { stroke-dashoffset: 700; } to { stroke-dashoffset: 0; } }
.pbar { transform-box: fill-box; transform-origin: bottom; animation: grow .6s both; animation-delay: calc(1s + var(--b) * 70ms); }
@keyframes grow { from { transform: scaleY(0); } }

/* KPI cards + count-up */
.kpis { display:grid; grid-template-columns: repeat(4,1fr); gap: 1rem; margin-bottom: 1.4rem; }
.kpi { background: var(--surface); border:1px solid var(--border); border-top:3px solid var(--c); border-radius: var(--radius);
  box-shadow: 0 1px 2px var(--shadow); padding: .95rem 1.1rem; animation: fadeUp .6s both; animation-delay: calc(var(--d) * 90ms); }
.kpi .l { color: var(--muted); font-size: .8rem; font-weight: 500; }
.kpi .v { font-size: 1.9rem; font-weight: 700; letter-spacing:-.02em; font-variant-numeric: tabular-nums; margin-top:.15rem; display: grid; color: var(--text); }
.v > span, .mini b > span { grid-area: 1 / 1; }
.mini b { display: grid; }
.cnt { counter-reset: n var(--n); animation: kcount 1.4s cubic-bezier(.2,.7,.2,1) both, khide .01s 1.4s both; }
.cnt::after { content: counter(n); }
.real { animation: kshow .01s 1.4s both; }
@keyframes kcount { from { --n: 0; } }
@keyframes khide { to { opacity: 0; } }
@keyframes kshow { from { opacity: 0; } }

/* steps + capabilities + strip */
.stApp .steps, .stApp .caps { list-style:none; margin:0 !important; padding:0 !important; padding-inline-start:0 !important; }
.steps { display:grid; grid-template-columns: repeat(3,1fr); gap:1rem; }
.steps li { background: var(--surface); border:1px solid var(--border); border-radius: var(--radius); padding: 1rem 1.1rem;
  box-shadow: 0 1px 2px var(--shadow); animation: fadeUp .6s both; animation-delay: calc(.2s + var(--d) * 100ms); }
.steps .n { display:inline-flex; width:24px; height:24px; border-radius:50%; background: var(--fill); color:#fff;
  align-items:center; justify-content:center; font-size:.75rem; font-weight:700; margin-bottom:.55rem; }
.steps li > b { display:block; font-size:.95rem; margin-bottom:.2rem; color: var(--text); }
.steps span.d { color: var(--muted); font-size:.85rem; line-height:1.5; }
.caps { display:grid; grid-template-columns: repeat(3,1fr); gap:.8rem; }
.caps li { display:flex; gap:.7rem; background: var(--surface); border:1px solid var(--border); border-radius: var(--radius);
  padding:.8rem 1rem; transition: border-color .15s, transform .15s; animation: fadeUp .6s both; animation-delay: calc(.3s + var(--d) * 70ms); }
.caps li:hover { border-color: var(--c); transform: translateY(-2px); }
.caps li::before { content:""; flex:none; width:4px; border-radius:2px; background: var(--c); }
.caps b { display:block; font-size:.9rem; color: var(--text); }
.caps span { color: var(--muted); font-size:.8rem; }
.marquee { overflow:hidden; margin: 1.6rem 0 .4rem; -webkit-mask-image: linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent);
  mask-image: linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent); }
.marquee .track { display:flex; gap:2.2rem; width:max-content; animation: scroll 30s linear infinite; }
.marquee span { color: var(--muted); font-size:.85rem; font-weight:500; white-space:nowrap; }
.marquee span::before { content:""; display:inline-block; width:6px; height:6px; border-radius:50%; background: var(--accent); margin-right:.5rem; vertical-align:middle; }
@keyframes scroll { to { transform: translateX(-50%); } }

/* html tables (theme-aware replacement for st.dataframe) */
.tbl-wrap { max-height: 360px; overflow: auto; border:1px solid var(--border); border-radius: 8px; background: var(--surface); }
.tbl { width:100%; border-collapse: collapse; font-size:.85rem; }
.tbl th { position: sticky; top:0; background: var(--surface2); color: var(--muted); font-weight:500; text-align:left; padding:.55rem .8rem; border-bottom:1px solid var(--border); }
.tbl td { padding:.5rem .8rem; border-bottom:1px solid var(--border); color: var(--text); font-variant-numeric: tabular-nums; }
.tbl tr:last-child td { border-bottom:0; }
.tbl td.r, .tbl th.r { text-align:right; }

/* native widgets, themed */
.stButton > button { width:100%; border-radius: 8px; font-weight:500; background: var(--surface); color: var(--text); border:1px solid var(--border2); }
.stButton > button:hover { border-color: var(--accent); color: var(--accent); }
.stButton > button[kind="primary"] { background: var(--fill); border-color: var(--fill); color:#fff; }
.stButton > button[kind="primary"]:hover { background: var(--fill-hover); border-color: var(--fill-hover); color:#fff; }
.stButton > button:focus-visible, [data-baseweb="select"] > div:focus-within { outline: 2px solid var(--accent); outline-offset: 2px; }
[data-testid="stSelectbox"] .react-aria-ComboBox > div, [data-testid="stSelectbox"] input { background: var(--surface) !important; border-color: var(--border2) !important; color: var(--text) !important; }
[data-testid="stSelectbox"] svg { fill: var(--muted) !important; color: var(--muted) !important; }
[role="listbox"], [role="listbox"] [role="option"], [role="listbox"] [role="option"] * { color: var(--text) !important; }
div:has(> [role="listbox"]), div:has(> div > [role="listbox"]), div:has(> div > div > [role="listbox"]), div:has(> div > div > div > [role="listbox"]) { background: var(--surface2) !important; border-color: var(--border) !important; }
[role="listbox"] [role="option"]:hover, [role="listbox"] [role="option"][data-focused], [role="listbox"] [role="option"][aria-selected="true"] { background: var(--hover) !important; }
.react-aria-Popover, .react-aria-ListBox { background: var(--surface2) !important; color: var(--text) !important; border: 1px solid var(--border); }
.react-aria-ListBoxItem, .react-aria-ListBoxItem * { background: transparent; color: var(--text) !important; }
.react-aria-ListBoxItem[data-focused], .react-aria-ListBoxItem[data-hovered], .react-aria-ListBoxItem[data-selected] { background: var(--hover) !important; }
[data-baseweb="select"] > div { background: var(--surface) !important; border-color: var(--border2) !important; color: var(--text) !important; }
[data-baseweb="select"] * { color: var(--text) !important; }
[data-baseweb="select"] svg { fill: var(--muted) !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"] { background: var(--surface2) !important; color: var(--text) !important; border: 1px solid var(--border); }
li[role="option"] { background: transparent !important; color: var(--text) !important; }
li[role="option"]:hover, li[aria-selected="true"] { background: var(--hover) !important; }
[data-testid="stFileUploader"] section { background: var(--surface2); border: 1.5px dashed var(--border2); border-radius: var(--radius); padding: 1.4rem; color: var(--text); }
[data-testid="stFileUploader"] section:hover { border-color: var(--accent); background: var(--hover); }
[data-testid="stFileUploader"] section *, [data-testid="stFileUploaderFile"] * { color: var(--muted) !important; }
[data-testid="stFileUploader"] button { background: var(--surface) !important; color: var(--text) !important; border:1px solid var(--border2) !important; }
[data-testid="stExpander"] details { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--text) !important; }
[data-testid="stAlert"] { background: var(--surface2); border:1px solid var(--border); color: var(--text); }
[data-testid="stToggle"] label p { color: var(--muted) !important; font-size: .8rem; }
.empty { text-align:center; padding: 3.5rem 1rem; color: var(--muted); }
.empty b { display:block; color: var(--text); font-size: 1rem; margin-bottom: .25rem; }
.foot { color: var(--muted); font-size: .78rem; margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--border); }

@media (max-width: 860px) { .steps, .caps, .kpis { grid-template-columns: 1fr 1fr; } .hero-title { font-size: 2rem; } .block-container { padding: 0 1rem 2rem; } }
@media (max-width: 560px) { .steps, .caps, .kpis { grid-template-columns: 1fr; } }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } .cnt { display: none !important; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Interactive background + spotlight (runs once; React Bits "Dot Grid" / "Spotlight Card" style, no dependencies)
st.html("""<script>
(function () {
  if (window.__cx) return; window.__cx = 1;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cv = document.createElement('canvas');
  cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:0;pointer-events:none;transition:opacity .5s;' +
    '-webkit-mask-image:radial-gradient(ellipse at 50% 25%,#000 25%,transparent 75%);mask-image:radial-gradient(ellipse at 50% 25%,#000 25%,transparent 75%)';
  document.body.appendChild(cv);
  var cx = cv.getContext('2d'), W, H, dpr = window.devicePixelRatio || 1, mx = -999, my = -999;
  function size() { W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  size(); addEventListener('resize', size);
  addEventListener('mousemove', function (e) {
    mx = e.clientX; my = e.clientY;
    var c = e.target.closest && e.target.closest('.kpi,.steps li,.caps li,.mini div');
    if (c) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); }
  });
  function frame() {
    var show = !!document.querySelector('.hero-title');
    cv.style.opacity = show ? 1 : 0;
    if (show) {
      var cs = getComputedStyle(document.documentElement), dot = cs.getPropertyValue('--dot').trim(), hot = cs.getPropertyValue('--dot-hot').trim();
      cx.clearRect(0, 0, W, H);
      for (var x = 16; x < W; x += 24) for (var y = 16; y < H; y += 24) {
        var k = reduce ? 0 : Math.max(0, 1 - Math.hypot(x - mx, y - my) / 120);
        cx.beginPath(); cx.arc(x, y, 1.1 + k * 2.6, 0, 6.2832);
        cx.fillStyle = k > 0 ? 'rgba(' + hot + ',' + (0.3 + k * 0.6) + ')' : 'rgba(' + dot + ',0.35)';
        cx.fill();
      }
    }
    if (!reduce) requestAnimationFrame(frame);
  }
  frame(); if (reduce) setInterval(frame, 1500);
})();
</script>""", unsafe_allow_javascript=True)


# ---------- Chart theme ----------
def apply_chart_theme():
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": BORDER, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": T["grid"], "grid.linewidth": .8, "axes.axisbelow": True,
        "font.size": 9, "axes.prop_cycle": plt.cycler(color=SERIES),
    })


apply_chart_theme()


def new_fig(w=8, h=3.4):
    return plt.subplots(figsize=(w, h))


def show(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def section(title, sub=""):
    st.markdown(f'<p class="section-title">{title}</p><p class="section-sub">{sub}</p>', unsafe_allow_html=True)


def group(title):
    st.markdown(f'<h2 class="group fade">{title}</h2>', unsafe_allow_html=True)
    return st.container()


def table(df, right=()):
    head = "".join(f'<th class="{"r" if c in right else ""}">{_html.escape(str(c))}</th>' for c in df.columns)
    rows = "".join("<tr>" + "".join(f'<td class="{"r" if c in right else ""}">{_html.escape(str(v))}</td>'
                                    for c, v in zip(df.columns, r)) + "</tr>" for r in df.itertuples(index=False))
    st.markdown(f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>',
                unsafe_allow_html=True)


def counter(value):
    return f'<span class="cnt" aria-hidden="true"></span><span class="real">{value:,}</span>'


def kpi(label, value, color, d):
    return (f'<div class="kpi" style="--c:{color};--n:{int(value)};--d:{d}"><div class="l">{label}</div>'
            f'<div class="v">{counter(value)}</div></div>')


FOOT = '<div class="foot">ChatDetective · Analysis runs locally; your chat never leaves this device.</div>'

MINI = "".join(
    f'<div style="--c:{c};--n:{v};--d:{i}"><small>{t}</small><b>{counter(v)}</b></div>'
    for i, (t, v, c) in enumerate([("Messages", 12480, SERIES[0]), ("Words", 96214, SERIES[1]),
                                   ("Media", 1032, SERIES[2]), ("Links", 487, SERIES[3])]))
BARS = "".join(f'<rect class="pbar" style="--b:{i}" x="{10 + i * 40}" y="{150 - h}" width="22" height="{h + 14}" rx="2"/>'
               for i, h in enumerate([0, 10, 22, 6, 30, 14, 38, 18, 32, 10]))
PREVIEW = f"""
<div class="preview">
  <div class="bar"><span></span><span></span><span></span><small>Sample preview</small></div>
  <div class="body">
    <div class="mini">{MINI}</div>
    <svg viewBox="0 0 420 170" role="img" aria-label="Sample message volume chart">
      <g class="grid-l"><line x1="0" y1="30" x2="420" y2="30"/><line x1="0" y1="80" x2="420" y2="80"/><line x1="0" y1="130" x2="420" y2="130"/></g>
      <g fill="{SERIES[1]}" opacity=".9">{BARS}</g>
      <polyline class="pline" fill="none" stroke="{SERIES[0]}" stroke-width="2.5" points="0,120 40,100 80,110 120,70 160,85 200,50 240,65 280,35 320,55 360,30 420,45"/>
    </svg>
  </div>
</div>
"""

STEPS = """
<ol class="steps">
  <li style="--d:0"><span class="n">1</span><b>Export from WhatsApp</b><span class="d">Open the chat, tap ⋮ → More → Export chat → Without media.</span></li>
  <li style="--d:1"><span class="n">2</span><b>Extract the zip</b><span class="d">Unzip the download and keep the <b style="display:inline">.txt</b> file.</span></li>
  <li style="--d:2"><span class="n">3</span><b>Upload and analyze</b><span class="d">Drop the file above, pick a person and view the dashboard.</span></li>
</ol>
"""

CAPS = "".join(f'<li style="--c:{c};--d:{i}"><div><b>{t}</b><span>{d}</span></div></li>' for i, (c, t, d) in enumerate([
    (SERIES[0], "Summary metrics", "Messages, words, media and links"),
    (SERIES[1], "Timelines", "Monthly and daily message volume"),
    (SERIES[2], "Activity", "Busiest days, months and hours"),
    (SERIES[3], "Contributors", "Share of messages per person"),
    (SERIES[4], "Language", "Word cloud and most common words"),
    (SERIES[0], "Emoji", "Frequency and distribution"),
]))
STRIP = "".join(f"<span>{t}</span>" for t in ["Message stats", "Timelines", "Weekly heatmap", "Top users", "Word cloud",
                                              "Common words", "Emoji analysis", "100% private"])

# ---------- Top bar with theme toggle ----------
c_logo, c_toggle = st.columns([5, 1], vertical_alignment="center")
with c_logo:
    st.markdown('<div class="topbar"><div class="logo"><i>C</i>ChatDetective</div>'
                '<span class="tag"><b></b>Runs locally · your chat stays on this device</span></div>', unsafe_allow_html=True)
with c_toggle:
    st.toggle("Dark mode", key="dark")
st.markdown('<div class="rule"></div>', unsafe_allow_html=True)

# ---------- Upload (always on the main page) ----------
has_file = st.session_state.get("chat_file") is not None

if not has_file:
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown('<p class="eyebrow">WhatsApp chat analytics</p>'
                    '<h1 class="hero-title"><span class="w" style="--i:0">See</span><span class="w" style="--i:1">what</span>'
                    '<span class="w" style="--i:2">your</span><span class="w" style="--i:3">chats</span>'
                    '<span class="w shine" style="--i:4">really</span><span class="w" style="--i:5">say</span></h1>'
                    '<p class="page-sub fade" style="animation-delay:.8s">Upload a chat export to explore message volume, activity '
                    'patterns, top contributors, common words and emoji usage.</p>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("**Upload your chat**")
            st.caption("Select the extracted .txt file (not the .zip).")
            st.file_uploader("Chat file", type=["txt"], key="chat_file", label_visibility="collapsed")
    with right:
        st.markdown(PREVIEW, unsafe_allow_html=True)

    st.markdown(f'<div class="marquee"><div class="track">{STRIP}{STRIP}{STRIP}{STRIP}</div></div>', unsafe_allow_html=True)
    st.markdown('<p class="section-title" style="margin-top:1.6rem">How it works</p>', unsafe_allow_html=True)
    st.markdown(STEPS, unsafe_allow_html=True)
    st.markdown('<p class="section-title" style="margin-top:2rem">What you get</p>', unsafe_allow_html=True)
    st.markdown(f'<ul class="caps">{CAPS}</ul>', unsafe_allow_html=True)
    st.markdown(FOOT, unsafe_allow_html=True)
    st.stop()

uploaded_file = st.session_state["chat_file"]

# ---------- Data ----------
data = uploaded_file.getvalue().decode("utf-8")
df = preprocessor.preprocess(data)

user_list = df['user'].unique().tolist()
if 'group_notification' in user_list:
    user_list.remove('group_notification')
user_list.sort()
user_list.insert(0, "Overall")

# ---------- Toolbar ----------
c_file, c_user, c_btn = st.columns([2, 2, 1], vertical_alignment="bottom")
with c_file:
    with st.expander(f"File: {uploaded_file.name}"):
        st.file_uploader("Replace file", type=["txt"], key="chat_file")
with c_user:
    selected_user = st.selectbox("Analyze for", user_list)
with c_btn:
    if st.button("Show analysis", type="primary"):
        st.session_state["ran"] = uploaded_file.name

if st.session_state.get("ran") != uploaded_file.name:
    st.markdown('<div class="empty"><b>File loaded</b>Select a person (or Overall), '
                'then choose Show analysis.</div>', unsafe_allow_html=True)
    st.stop()

# ---------- Dashboard ----------
num_messages, words, num_media_message, num_links = helper.fetch_stats(selected_user, df)

st.markdown(f'<h1 class="page-title">{_html.escape(str(selected_user))}</h1>'
            f'<p class="page-sub">Chat analysis · {df["only_date"].min()} to {df["only_date"].max()}</p>',
            unsafe_allow_html=True)

st.markdown('<div class="kpis">'
            + kpi("Messages", num_messages, SERIES[0], 0) + kpi("Words", words, SERIES[1], 1)
            + kpi("Media shared", num_media_message, SERIES[2], 2) + kpi("Links shared", num_links, SERIES[3], 3)
            + '</div>', unsafe_allow_html=True)

tab_time = group("Timelines")
tab_activity = group("Activity")
tab_lang = group("Language")
tab_emoji = group("Emoji")

with tab_time:
    section("Monthly", "Messages per month")
    timeline = helper.monthly_timeline(selected_user, df)
    with st.container(border=True):
        fig, ax = new_fig()
        ax.plot(timeline['time'], timeline['message'], color=SERIES[0], lw=2)
        ax.fill_between(timeline['time'], timeline['message'], color=SERIES[0], alpha=.1)
        plt.xticks(rotation=60, ha="right")
        show(fig)

    section("Daily", "Messages per day")
    daily = helper.daily_timeline(selected_user, df)
    with st.container(border=True):
        fig, ax = new_fig()
        ax.plot(daily['only_date'], daily['message'], color=SERIES[1], lw=1.4)
        plt.xticks(rotation=45, ha="right")
        show(fig)

with tab_activity:
    section("Busiest periods", "Messages by weekday and by month")
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.caption("By weekday")
            busy_day = helper.week_activity_map(selected_user, df)
            fig, ax = new_fig(5, 3.4)
            ax.bar(busy_day.index, busy_day.values, color=SERIES[0], width=.6)
            plt.xticks(rotation=45, ha="right")
            show(fig)
    with col2:
        with st.container(border=True):
            st.caption("By month")
            busy_month = helper.month_activity_map(selected_user, df)
            fig, ax = new_fig(5, 3.4)
            ax.bar(busy_month.index, busy_month.values, color=SERIES[2], width=.6)
            plt.xticks(rotation=45, ha="right")
            show(fig)

    section("Weekly heatmap", "Message count by day and hour")
    user_heatmap = helper.activity_heatmap(selected_user, df)
    with st.container(border=True):
        fig, ax = new_fig(10, 4)
        sns.heatmap(user_heatmap, cmap=T["heat"], ax=ax, linewidths=.5, linecolor=SURFACE, cbar_kws={"shrink": .8})
        ax.grid(False)
        ax.set_xlabel("")
        ax.set_ylabel("")
        show(fig)

    if selected_user == 'Overall':
        section("Contributors", "Share of messages per person")
        x, new_df = helper.most_bust_users(df)
        col1, col2 = st.columns([3, 2])
        with col1:
            with st.container(border=True):
                fig, ax = new_fig(6, 3.4)
                ax.bar(x.index, x.values, color=SERIES[3], width=.6)
                plt.xticks(rotation=45, ha="right")
                show(fig)
        with col2:
            table(new_df, right=("Percent",))

with tab_lang:
    col1, col2 = st.columns(2)
    with col1:
        section("Word cloud", "Most frequent words")
        df_wc = helper.create_wordcloud(selected_user, df)
        df_wc.background_color = SURFACE
        df_wc = df_wc.recolor(colormap=T["cloud"])
        with st.container(border=True):
            fig, ax = new_fig(5, 5)
            ax.imshow(df_wc.to_array())
            ax.axis("off")
            show(fig)
    with col2:
        section("Most common words", "Top 20, stop-words removed")
        most_common_df = helper.most_common_words(selected_user, df)
        words_df = most_common_df.rename(columns={0: 'Word', 1: 'Count'})
        st.altair_chart(
            alt.Chart(words_df).mark_bar(color=SERIES[4], cornerRadiusEnd=2).encode(
                x=alt.X('Count:Q', title=None),
                y=alt.Y('Word:N', sort=None, title=None, axis=alt.Axis(labelOverlap=False, labelLimit=140)),
                tooltip=['Word', 'Count']).properties(height=24 * len(words_df))
            .configure(background=SURFACE)
            .configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, gridColor=T["grid"], domainColor=BORDER, tickColor=BORDER, labelFontSize=12))

with tab_emoji:
    section("Emoji usage", "Frequency and share of the top five")
    emoji_df = helper.emoji_helper(selected_user, df)
    if emoji_df.empty:
        st.info("No emojis were sent in the chat.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            table(emoji_df.assign(Emoji=emoji_df['Emoji'] + '️'), right=("Count",))
        with col2:
            top = emoji_df.head().copy()
            top['Emoji'] = top['Emoji'] + '️'
            top['Share'] = (top['Count'] / top['Count'].sum() * 100).map(lambda v: f"{v:.1f}%")
            base = alt.Chart(top).encode(
                theta=alt.Theta('Count:Q', stack=True),
                order=alt.Order('Count:Q', sort='descending'),
                color=alt.Color('Emoji:N', legend=None,
                                scale=alt.Scale(domain=list(top['Emoji']), range=SERIES[:len(top)])),
                tooltip=['Emoji', 'Count', 'Share'])
            pie = base.mark_arc(outerRadius=120, stroke=SURFACE, strokeWidth=2)
            pct = base.mark_text(radius=82, fontWeight="bold", size=13).encode(text='Share:N', color=alt.value("white"))
            icons = base.mark_text(radius=148, size=28).encode(text='Emoji:N', color=alt.value(TEXT))
            with st.container(border=True):
                st.altair_chart((pie + pct + icons).properties(width=360, height=360).configure(background=SURFACE)
                                .configure_view(stroke=None))

st.markdown(FOOT, unsafe_allow_html=True)
