import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt

st.set_page_config(page_title="ChatXplore", page_icon="💬", layout="wide", initial_sidebar_state="collapsed")

# ---------- Design tokens (single source of truth) ----------
BG, SURFACE, BORDER = "#f6f7f9", "#ffffff", "#e4e7ec"
TEXT, MUTED = "#101828", "#667085"
ACCENT = "#2b4a8b"            # navy: primary actions + primary data series
SERIES = ["#2b4a8b", "#3c8d93", "#b9822f", "#a8506a", "#4d8a5f"]   # categorical, muted, solid

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
@property --n {{ syntax: '<integer>'; initial-value: 0; inherits: true; }}

:root {{ --bg:{BG}; --surface:{SURFACE}; --border:{BORDER}; --text:{TEXT}; --muted:{MUTED}; --accent:{ACCENT};
        --radius:10px; --shadow:0 1px 2px rgba(16,24,40,.06), 0 1px 3px rgba(16,24,40,.04); }}
html, body, .stApp, [class*="css"] {{ font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }}
.stApp {{ background: var(--bg); color: var(--text); }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{ display: none; }}
.block-container {{ padding: 0 2.5rem 3rem; max-width: 1180px; }}

/* top bar */
.topbar {{ display:flex; align-items:center; justify-content:space-between; padding: 1.1rem 0; margin-bottom: 1.8rem;
  border-bottom: 1px solid var(--border); }}
.logo {{ display:flex; align-items:center; gap:.6rem; font-weight:700; font-size:1.05rem; letter-spacing:-.01em; }}
.logo i {{ width:26px; height:26px; border-radius:7px; background: var(--accent); display:inline-flex; align-items:center;
  justify-content:center; color:#fff; font-style:normal; font-size:.8rem; font-weight:700; }}
.tag {{ font-size:.75rem; color: var(--muted); border:1px solid var(--border); background: var(--surface);
  padding:.25rem .65rem; border-radius:999px; }}
.tag b {{ display:inline-block; width:7px; height:7px; border-radius:50%; background:#4d8a5f; margin-right:.4rem; }}

/* type scale */
h1, h2, h3 {{ color: var(--text); letter-spacing: -.02em; }}
.hero-title {{ font-size: 2.6rem; font-weight: 700; line-height: 1.12; margin: .2rem 0 .9rem; letter-spacing:-.03em; }}
.hero-title em {{ font-style: normal; color: var(--accent); }}
.page-title {{ font-size: 1.6rem; font-weight: 700; line-height: 1.25; margin: 0; }}
.page-sub {{ color: var(--muted); font-size: .95rem; line-height: 1.6; margin: .35rem 0 1.4rem; max-width: 56ch; }}
.section-title {{ font-size: 1.05rem; font-weight: 600; margin: 1.2rem 0 .15rem; }}
.section-sub {{ color: var(--muted); font-size: .85rem; margin: 0 0 .8rem; }}
.eyebrow {{ color: var(--accent); font-size: .75rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }}

/* panels */
.panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: 1.1rem 1.25rem; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: var(--surface); border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important; box-shadow: var(--shadow); }}

/* sample preview */
.preview {{ background: var(--surface); border:1px solid var(--border); border-radius: 14px; box-shadow: 0 8px 24px rgba(16,24,40,.08);
  overflow:hidden; }}
.preview .bar {{ display:flex; align-items:center; gap:.4rem; padding:.6rem .9rem; border-bottom:1px solid var(--border); background:#fafbfc; }}
.preview .bar span {{ width:9px; height:9px; border-radius:50%; background:#d0d5dd; }}
.preview .bar small {{ margin-left:auto; color: var(--muted); font-size:.7rem; }}
.preview .body {{ padding: 1rem; }}
.mini {{ display:grid; grid-template-columns: repeat(4,1fr); gap:.6rem; margin-bottom: .9rem; }}
.mini div {{ border:1px solid var(--border); border-top:3px solid var(--c); border-radius:8px; padding:.5rem .6rem; }}
.mini small {{ display:block; color: var(--muted); font-size:.65rem; }}
.mini b {{ font-size:1.05rem; font-variant-numeric: tabular-nums; }}
.preview svg {{ width:100%; height:auto; display:block; }}

/* KPI row */
.kpis {{ display:grid; grid-template-columns: repeat(4,1fr); gap: 1rem; margin-bottom: 1.4rem; }}
.kpi {{ background: var(--surface); border:1px solid var(--border); border-top:3px solid var(--c); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: .95rem 1.1rem; transition: border-color .15s, box-shadow .15s; }}
.kpi:hover {{ box-shadow: 0 4px 12px rgba(16,24,40,.08); }}
.kpi .l {{ color: var(--muted); font-size: .8rem; font-weight: 500; }}
.kpi .v {{ font-size: 1.9rem; font-weight: 700; letter-spacing:-.02em; font-variant-numeric: tabular-nums; margin-top:.15rem;
  display: grid; }}
.kpi .v > span {{ grid-area: 1 / 1; }}
/* count-up on first view: a CSS counter runs 0 -> value, then the exact formatted number takes over */
.kpi .cnt {{ counter-reset: n var(--n); animation: kcount 1.4s cubic-bezier(.2,.7,.2,1) both, khide .01s 1.4s forwards; }}
.kpi .cnt::after {{ content: counter(n); }}
.kpi .real {{ opacity: 0; animation: kshow .01s 1.4s forwards; }}
@keyframes kcount {{ from {{ --n: 0; }} }}
@keyframes khide {{ to {{ opacity: 0; }} }}
@keyframes kshow {{ to {{ opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .kpi .cnt {{ display: none; }} .kpi .real {{ opacity: 1; animation: none; }} }}

/* steps + capabilities */
.steps {{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns: repeat(3,1fr); gap:1rem; }}
.steps li {{ background: var(--surface); border:1px solid var(--border); border-radius: var(--radius); padding: 1rem 1.1rem;
  box-shadow: var(--shadow); }}
.steps .n {{ display:inline-flex; width:24px; height:24px; border-radius:50%; background: var(--accent); color:#fff;
  align-items:center; justify-content:center; font-size:.75rem; font-weight:700; margin-bottom:.55rem; }}
.steps li > b {{ display:block; font-size:.95rem; margin-bottom:.2rem; }}
.steps span.d {{ color: var(--muted); font-size:.85rem; line-height:1.5; }}
.caps {{ margin:0; padding:0; list-style:none; display:grid; grid-template-columns: repeat(3,1fr); gap:.8rem; }}
.caps li {{ display:flex; gap:.7rem; background: var(--surface); border:1px solid var(--border); border-radius: var(--radius);
  padding:.8rem 1rem; transition: border-color .15s, transform .15s; }}
.caps li:hover {{ border-color: var(--c); transform: translateY(-1px); }}
.caps li::before {{ content:""; flex:none; width:4px; border-radius:2px; background: var(--c); }}
.caps b {{ display:block; font-size:.9rem; }}
.caps span {{ color: var(--muted); font-size:.8rem; }}
@media (max-width: 860px) {{ .steps, .caps, .kpis {{ grid-template-columns: 1fr 1fr; }} .hero-title {{ font-size: 2rem; }}
  .block-container {{ padding: 0 1rem 2rem; }} }}
@media (max-width: 560px) {{ .steps, .caps, .kpis {{ grid-template-columns: 1fr; }} }}

/* section groups */
.group {{ font-size: 1.25rem; font-weight: 700; margin: 2.2rem 0 .4rem; padding-bottom: .5rem; border-bottom: 1px solid var(--border); }}

/* (tabs unused) */
.stTabs [data-baseweb="tab-list"] {{ gap: 1.5rem; border-bottom: 1px solid var(--border); }}
.stTabs [data-baseweb="tab"] {{ padding: .6rem 0; color: var(--muted); font-weight: 500; }}
.stTabs [aria-selected="true"] {{ color: var(--text); font-weight: 600; }}
.stTabs [data-baseweb="tab-highlight"] {{ background: var(--accent); height: 2px; }}

/* inputs + buttons */
.stButton > button {{ width: 100%; border-radius: 8px; font-weight: 500; box-shadow: var(--shadow); }}
.stButton > button[kind="primary"] {{ background: var(--accent); border-color: var(--accent); color:#fff; }}
.stButton > button[kind="primary"]:hover {{ background:#223c72; border-color:#223c72; color:#fff; }}
.stButton > button:focus-visible, [data-baseweb="select"] > div:focus-within {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
[data-testid="stFileUploader"] section {{ background: #f8f9fb; border: 1.5px dashed #b8c0cc; border-radius: var(--radius); padding: 1.4rem; }}
[data-testid="stFileUploader"] section:hover {{ border-color: var(--accent); background:#f3f6fb; }}
[data-testid="stDataFrame"] {{ border: 1px solid var(--border); border-radius: 8px; overflow:hidden; }}
.empty {{ text-align:center; padding: 3.5rem 1rem; color: var(--muted); }}
.empty b {{ display:block; color: var(--text); font-size: 1rem; margin-bottom: .25rem; }}
.foot {{ color: var(--muted); font-size: .78rem; margin-top: 3rem; padding-top: 1rem; border-top: 1px solid var(--border); }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------- Chart theme ----------
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": BORDER, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#eef0f3", "grid.linewidth": .8, "axes.axisbelow": True,
    "font.size": 9, "axes.prop_cycle": plt.cycler(color=SERIES),
})


def new_fig(w=8, h=3.4):
    return plt.subplots(figsize=(w, h))


def show(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def section(title, sub=""):
    st.markdown(f'<p class="section-title">{title}</p><p class="section-sub">{sub}</p>', unsafe_allow_html=True)


def kpi(label, value, color):
    return (f'<div class="kpi" style="--c:{color};--n:{int(value)}"><div class="l">{label}</div>'
            f'<div class="v"><span class="cnt" aria-hidden="true"></span><span class="real">{value:,}</span></div></div>')


TOPBAR = ('<div class="topbar"><div class="logo"><i>C</i>ChatXplore</div>'
          '<span class="tag"><b></b>Runs locally · your chat stays on this device</span></div>')
FOOT = '<div class="foot">ChatXplore · Analysis runs locally; your chat never leaves this device.</div>'

PREVIEW = f"""
<div class="preview">
  <div class="bar"><span></span><span></span><span></span><small>Sample preview</small></div>
  <div class="body">
    <div class="mini">
      <div style="--c:{SERIES[0]}"><small>Messages</small><b>12,480</b></div>
      <div style="--c:{SERIES[1]}"><small>Words</small><b>96,214</b></div>
      <div style="--c:{SERIES[2]}"><small>Media</small><b>1,032</b></div>
      <div style="--c:{SERIES[3]}"><small>Links</small><b>487</b></div>
    </div>
    <svg viewBox="0 0 420 170" role="img" aria-label="Sample message volume chart">
      <g stroke="#eef0f3"><line x1="0" y1="30" x2="420" y2="30"/><line x1="0" y1="80" x2="420" y2="80"/><line x1="0" y1="130" x2="420" y2="130"/></g>
      <polyline fill="none" stroke="{SERIES[0]}" stroke-width="2.5" points="0,120 40,100 80,110 120,70 160,85 200,50 240,65 280,35 320,55 360,30 420,45"/>
      <g fill="{SERIES[1]}"><rect x="10" y="150" width="22" height="14" rx="2"/><rect x="50" y="140" width="22" height="24" rx="2"/>
      <rect x="90" y="128" width="22" height="36" rx="2"/><rect x="130" y="144" width="22" height="20" rx="2"/>
      <rect x="170" y="120" width="22" height="44" rx="2"/><rect x="210" y="136" width="22" height="28" rx="2"/>
      <rect x="250" y="112" width="22" height="52" rx="2"/><rect x="290" y="132" width="22" height="32" rx="2"/>
      <rect x="330" y="118" width="22" height="46" rx="2"/><rect x="370" y="140" width="22" height="24" rx="2"/></g>
    </svg>
  </div>
</div>
"""

STEPS = """
<ol class="steps">
  <li><span class="n">1</span><b>Export from WhatsApp</b><span class="d">Open the chat, tap ⋮ → More → Export chat → Without media.</span></li>
  <li><span class="n">2</span><b>Extract the zip</b><span class="d">Unzip the download and keep the <b style="display:inline">.txt</b> file.</span></li>
  <li><span class="n">3</span><b>Upload and analyze</b><span class="d">Drop the file above, pick a person and view the dashboard.</span></li>
</ol>
"""

CAPS = "".join(f'<li style="--c:{c}"><div><b>{t}</b><span>{d}</span></div></li>' for c, t, d in [
    (SERIES[0], "Summary metrics", "Messages, words, media and links"),
    (SERIES[1], "Timelines", "Monthly and daily message volume"),
    (SERIES[2], "Activity", "Busiest days, months and hours"),
    (SERIES[3], "Contributors", "Share of messages per person"),
    (SERIES[4], "Language", "Word cloud and most common words"),
    (SERIES[0], "Emoji", "Frequency and distribution"),
])

st.markdown(TOPBAR, unsafe_allow_html=True)

# ---------- Upload (always on the main page) ----------
has_file = st.session_state.get("chat_file") is not None

if not has_file:
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.markdown('<p class="eyebrow">WhatsApp chat analytics</p>'
                    '<h1 class="hero-title">See what your chats <em>really</em> say</h1>'
                    '<p class="page-sub">Upload a chat export to explore message volume, activity patterns, '
                    'top contributors, common words and emoji usage.</p>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("**Upload your chat**")
            st.caption("Select the extracted .txt file (not the .zip).")
            st.file_uploader("Chat file", type=["txt"], key="chat_file", label_visibility="collapsed")
    with right:
        st.markdown(PREVIEW, unsafe_allow_html=True)

    st.markdown('<p class="section-title" style="margin-top:2.2rem">How it works</p>', unsafe_allow_html=True)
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

st.markdown(f'<h1 class="page-title">{selected_user}</h1>'
            f'<p class="page-sub">Chat analysis · {df["only_date"].min()} to {df["only_date"].max()}</p>',
            unsafe_allow_html=True)

st.markdown('<div class="kpis">'
            + kpi("Messages", num_messages, SERIES[0]) + kpi("Words", words, SERIES[1])
            + kpi("Media shared", num_media_message, SERIES[2]) + kpi("Links shared", num_links, SERIES[3])
            + '</div>', unsafe_allow_html=True)

def group(title):
    st.markdown(f'<h2 class="group">{title}</h2>', unsafe_allow_html=True)
    return st.container()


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
        ax.fill_between(timeline['time'], timeline['message'], color=SERIES[0], alpha=.08)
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
        sns.heatmap(user_heatmap, cmap="Blues", ax=ax, linewidths=.5, linecolor=SURFACE, cbar_kws={"shrink": .8})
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
            st.dataframe(new_df, hide_index=True)

with tab_lang:
    col1, col2 = st.columns(2)
    with col1:
        section("Word cloud", "Most frequent words")
        df_wc = helper.create_wordcloud(selected_user, df)
        with st.container(border=True):
            fig, ax = new_fig(5, 5)
            ax.imshow(df_wc)
            ax.axis("off")
            show(fig)
    with col2:
        section("Most common words", "Top 20, stop-words removed")
        most_common_df = helper.most_common_words(selected_user, df)
        with st.container(border=True):
            words_df = most_common_df.rename(columns={0: 'Word', 1: 'Count'})
            st.altair_chart(
                alt.Chart(words_df).mark_bar(color=SERIES[4], cornerRadiusEnd=2).encode(
                    x=alt.X('Count:Q', title=None), y=alt.Y('Word:N', sort=None, title=None, axis=alt.Axis(labelOverlap=False, labelLimit=140)),
                    tooltip=['Word', 'Count']).properties(height=24 * len(words_df)))

with tab_emoji:
    section("Emoji usage", "Frequency and share of the top five")
    emoji_df = helper.emoji_helper(selected_user, df)
    if emoji_df.empty:
        st.info("No emojis were sent in the chat.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emoji_df.assign(Emoji=emoji_df['Emoji'] + '\ufe0f'), hide_index=True)
        with col2:
            top = emoji_df.head().copy()
            top['Emoji'] = top['Emoji'] + '\ufe0f'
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
                st.altair_chart((pie + pct + icons).properties(width=360, height=360))

st.markdown(FOOT, unsafe_allow_html=True)
