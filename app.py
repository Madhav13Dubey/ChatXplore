import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="ChatXplore · WhatsApp Chat Analyzer", page_icon="💬", layout="wide")

# ---------- Design tokens ----------
BG, CARD, TEXT, MUTED = "#0b1020", "#131a30", "#e6e9f5", "#8b93b0"
PURPLE, CYAN, PINK, AMBER, GREEN = "#8b5cf6", "#22d3ee", "#f472b6", "#fbbf24", "#34d399"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
@property --n {{ syntax: '<integer>'; initial-value: 0; inherits: true; }}

html, body, [class*="css"], .stApp {{ font-family: 'Inter', sans-serif; }}
.stApp {{ background: {BG}; color: {TEXT}; }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
.block-container {{ padding-top: 1.5rem; max-width: 1200px; }}

/* animated aurora background */
.stApp::before, .stApp::after {{
  content:""; position: fixed; z-index: 0; border-radius: 50%; filter: blur(90px);
  opacity: .35; pointer-events: none; animation: drift 18s ease-in-out infinite alternate;
}}
.stApp::before {{ width: 520px; height: 520px; background: {PURPLE}; top: -140px; left: -120px; }}
.stApp::after  {{ width: 460px; height: 460px; background: {CYAN}; bottom: -160px; right: -120px; animation-delay: -9s; }}
@keyframes drift {{ to {{ transform: translate(80px, 60px) scale(1.15); }} }}
.main, [data-testid="stMain"], [data-testid="stSidebar"] {{ position: relative; z-index: 1; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: rgba(19,26,48,.85); backdrop-filter: blur(14px);
  border-right: 1px solid rgba(255,255,255,.07); }}
.brand {{ font-weight: 800; font-size: 1.35rem; letter-spacing: -.02em; }}
.brand span, .grad {{ background: linear-gradient(90deg,{PURPLE},{CYAN}); -webkit-background-clip: text;
  background-clip: text; color: transparent; }}
.side-note {{ color: {MUTED}; font-size: .8rem; line-height: 1.5; }}

/* hero */
.hero {{ text-align: center; padding: 3.5rem 1rem 2rem; animation: fadeUp .9s ease both; }}
.pill {{ display:inline-block; padding: .35rem .9rem; border-radius: 999px; font-size: .78rem; font-weight: 600;
  color: {CYAN}; background: rgba(34,211,238,.1); border: 1px solid rgba(34,211,238,.3); margin-bottom: 1.2rem; }}
.hero h1 {{ font-size: clamp(2.4rem, 6vw, 4.4rem); font-weight: 800; letter-spacing: -.04em; line-height: 1.05; margin: 0 0 1rem; }}
.hero h1 .grad {{ background-size: 200% auto; animation: shine 5s linear infinite;
  background-image: linear-gradient(90deg,{PURPLE},{CYAN},{PINK},{PURPLE}); }}
@keyframes shine {{ to {{ background-position: 200% center; }} }}
.hero p {{ color: {MUTED}; font-size: 1.1rem; max-width: 620px; margin: 0 auto 1.6rem; }}
.chat {{ display:inline-flex; flex-direction:column; gap:.5rem; margin-top: .5rem; }}
.bubble {{ padding:.55rem .95rem; border-radius: 16px; font-size:.88rem; max-width: 260px; text-align:left;
  animation: pop .6s cubic-bezier(.2,1.4,.4,1) both; }}
.bubble.l {{ background: {CARD}; border: 1px solid rgba(255,255,255,.08); align-self:flex-start; }}
.bubble.r {{ background: linear-gradient(135deg,{PURPLE},#6366f1); align-self:flex-end; }}
.bubble:nth-child(1){{animation-delay:.5s}} .bubble:nth-child(2){{animation-delay:.9s}} .bubble:nth-child(3){{animation-delay:1.3s}}
@keyframes pop {{ from {{ opacity:0; transform: translateY(14px) scale(.9); }} }}
@keyframes fadeUp {{ from {{ opacity:0; transform: translateY(24px); }} }}

/* feature + step cards */
.grid {{ display:grid; grid-template-columns: repeat(auto-fit,minmax(230px,1fr)); gap: 1rem; margin: 1.2rem 0; }}
.fcard {{ background: {CARD}; border:1px solid rgba(255,255,255,.07); border-radius: 18px; padding: 1.3rem;
  transition: transform .25s, border-color .25s, box-shadow .25s; animation: fadeUp .8s ease both; }}
.fcard:hover {{ transform: translateY(-6px); border-color: rgba(139,92,246,.6); box-shadow: 0 14px 40px -12px rgba(139,92,246,.45); }}
.fcard .ic {{ font-size: 1.7rem; margin-bottom:.5rem; }}
.fcard h4 {{ margin:0 0 .3rem; font-size: 1.02rem; }}
.fcard p {{ margin:0; color:{MUTED}; font-size:.88rem; line-height:1.5; }}
.grid .fcard:nth-child(2){{animation-delay:.1s}} .grid .fcard:nth-child(3){{animation-delay:.2s}} .grid .fcard:nth-child(4){{animation-delay:.3s}}
.step-n {{ width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:.85rem; margin-bottom:.6rem; background: linear-gradient(135deg,{PURPLE},{CYAN}); color:#fff; }}
.h2 {{ text-align:center; font-size:1.5rem; font-weight:700; letter-spacing:-.02em; margin: 2.2rem 0 .2rem; }}

/* dashboard */
.dash-title {{ font-size: 1.9rem; font-weight: 800; letter-spacing:-.03em; margin:0; animation: fadeUp .6s ease both; }}
.dash-sub {{ color:{MUTED}; margin: .2rem 0 1.2rem; }}
.sec {{ margin: 2rem 0 .8rem; animation: fadeUp .7s ease both; }}
.sec h3 {{ margin:0; font-size:1.25rem; font-weight:700; letter-spacing:-.02em; }}
.sec h3::before {{ content:""; display:inline-block; width:4px; height:1em; margin-right:.6rem; vertical-align:-.12em;
  border-radius:2px; background: linear-gradient({PURPLE},{CYAN}); }}
.sec p {{ margin:.15rem 0 0 .9rem; color:{MUTED}; font-size:.85rem; }}

.kpis {{ display:grid; grid-template-columns: repeat(auto-fit,minmax(200px,1fr)); gap:1rem; }}
.kpi {{ position:relative; overflow:hidden; background:{CARD}; border:1px solid rgba(255,255,255,.07);
  border-radius:18px; padding:1.2rem 1.3rem; animation: fadeUp .7s ease both; transition: transform .25s; }}
.kpi:hover {{ transform: translateY(-4px); }}
.kpi::before {{ content:""; position:absolute; inset:0 0 auto 0; height:3px; background: var(--c); }}
.kpi .lbl {{ color:{MUTED}; font-size:.78rem; font-weight:600; text-transform:uppercase; letter-spacing:.08em; }}
.kpi .num {{ font-size:2.2rem; font-weight:800; letter-spacing:-.03em; margin-top:.25rem;
  counter-reset: n var(--n); animation: count 1.4s cubic-bezier(.2,.8,.2,1) both; }}
.kpi .num::after {{ content: counter(n); }}
.kpi .ic {{ position:absolute; right:1rem; top:1rem; font-size:1.5rem; opacity:.85; }}
@keyframes count {{ from {{ --n: 0; }} }}
.kpis .kpi:nth-child(2){{animation-delay:.08s}} .kpis .kpi:nth-child(3){{animation-delay:.16s}} .kpis .kpi:nth-child(4){{animation-delay:.24s}}

/* chart cards (st.container(border=True)) */
[data-testid="stVerticalBlockBorderWrapper"] {{ background:{CARD}; border:1px solid rgba(255,255,255,.07) !important;
  border-radius:18px !important; padding:.4rem; animation: fadeUp .7s ease both; }}

/* widgets */
.stButton > button {{ width:100%; border:0; border-radius:12px; padding:.7rem 1rem; font-weight:700; color:#fff;
  background: linear-gradient(135deg,{PURPLE},#6366f1); transition: transform .2s, box-shadow .2s; }}
.stButton > button:hover {{ transform: translateY(-2px); box-shadow: 0 10px 28px -8px {PURPLE}; color:#fff; }}
[data-testid="stFileUploader"] section {{ background: rgba(255,255,255,.03); border:1.5px dashed rgba(139,92,246,.5);
  border-radius:14px; }}
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow:hidden; }}
.ready {{ text-align:center; padding:3rem 1rem; color:{MUTED}; animation: fadeUp .7s ease both; }}
.ready .big {{ font-size:3rem; animation: float 3s ease-in-out infinite; }}
@keyframes float {{ 50% {{ transform: translateY(-10px); }} }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation: none !important; }} }}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------- Matplotlib dark theme ----------
plt.rcParams.update({
    "figure.facecolor": "none", "axes.facecolor": "none", "savefig.facecolor": "none",
    "text.color": TEXT, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": "#2a3354", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#222b4a", "grid.linewidth": .6, "axes.axisbelow": True,
    "font.size": 10,
})


def new_fig(w=7, h=3.6):
    return plt.subplots(figsize=(w, h))


def show(fig):
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def section(title, sub=""):
    st.markdown(f'<div class="sec"><h3>{title}</h3>{f"<p>{sub}</p>" if sub else ""}</div>', unsafe_allow_html=True)


def kpi(label, value, icon, color):
    return (f'<div class="kpi" style="--c:{color};--n:{int(value)}"><span class="ic">{icon}</span>'
            f'<div class="lbl">{label}</div><div class="num"></div></div>')


# ---------- Sidebar ----------
st.sidebar.markdown('<div class="brand">💬 Chat<span>Xplore</span></div>', unsafe_allow_html=True)
st.sidebar.markdown('<p class="side-note">Upload your exported WhatsApp chat (<b>.txt</b>, not the zip).</p>',
                    unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader("Chat file", type=["txt"], label_visibility="collapsed")

# ---------- Landing ----------
def landing():
    st.markdown(f"""
    <div class="hero">
      <div class="pill">✨ Private · Runs locally · No data leaves your device</div>
      <h1>Turn your chats into<br><span class="grad">beautiful insights</span></h1>
      <p>Drop in a WhatsApp export and explore who talks most, when you're most active, your favourite words and emojis — in seconds.</p>
      <div class="chat">
        <div class="bubble l">Who texts the most in our group? 🤔</div>
        <div class="bubble r">ChatXplore knows 📊</div>
        <div class="bubble l">Show me the heatmap! 🔥</div>
      </div>
    </div>
    <div class="h2">Everything your chat is hiding</div>
    <div class="grid">
      <div class="fcard"><div class="ic">📊</div><h4>Chat statistics</h4><p>Messages, words, media and links at a glance.</p></div>
      <div class="fcard"><div class="ic">📈</div><h4>Activity timelines</h4><p>Daily &amp; monthly trends plus busiest days and months.</p></div>
      <div class="fcard"><div class="ic">🔥</div><h4>Weekly heatmap</h4><p>See exactly which hours your chat comes alive.</p></div>
      <div class="fcard"><div class="ic">😄</div><h4>Words &amp; emojis</h4><p>Word cloud, top words and your emoji personality.</p></div>
    </div>
    <div class="h2">Get started in 3 steps</div>
    <div class="grid">
      <div class="fcard"><div class="step-n">1</div><h4>Export from WhatsApp</h4><p>Open chat → ⋮ → More → Export chat → <b>Without media</b>.</p></div>
      <div class="fcard"><div class="step-n">2</div><h4>Extract the zip</h4><p>Unzip it and pick the <b>.txt</b> file inside.</p></div>
      <div class="fcard"><div class="step-n">3</div><h4>Upload &amp; analyze</h4><p>Use the sidebar uploader, choose a person, hit Show Analysis.</p></div>
    </div>
    """, unsafe_allow_html=True)


if uploaded_file is None:
    landing()
    st.stop()

# ---------- Data ----------
data = uploaded_file.getvalue().decode("utf-8")
df = preprocessor.preprocess(data)

user_list = df['user'].unique().tolist()
if 'group_notification' in user_list:
    user_list.remove('group_notification')
user_list.sort()
user_list.insert(0, "Overall")
selected_user = st.sidebar.selectbox("Analyze for", user_list)
run = st.sidebar.button("🚀 Show Analysis")

if not run:
    st.markdown('<div class="ready"><div class="big">🎯</div><h3>File loaded — you\'re all set</h3>'
                '<p>Pick a person (or Overall) in the sidebar and press <b>Show Analysis</b>.</p></div>',
                unsafe_allow_html=True)
    st.stop()

# ---------- Dashboard ----------
num_messages, words, num_media_message, num_links = helper.fetch_stats(selected_user, df)

st.markdown(f'<h1 class="dash-title">Analysis for <span class="grad">{selected_user}</span></h1>'
            f'<p class="dash-sub">Here is what your chat looks like.</p>', unsafe_allow_html=True)

st.markdown('<div class="kpis">'
            + kpi("Total Messages", num_messages, "💬", PURPLE)
            + kpi("Total Words", words, "📝", CYAN)
            + kpi("Media Shared", num_media_message, "🖼️", PINK)
            + kpi("Links Shared", num_links, "🔗", AMBER)
            + '</div>', unsafe_allow_html=True)

# Monthly timeline
section("Monthly Timeline", "Messages per month")
timeline = helper.monthly_timeline(selected_user, df)
with st.container(border=True):
    fig, ax = new_fig(9, 3.6)
    ax.plot(timeline['time'], timeline['message'], color=PURPLE, lw=2.5, marker="o", ms=5)
    ax.fill_between(timeline['time'], timeline['message'], color=PURPLE, alpha=.18)
    plt.xticks(rotation=60, ha="right")
    show(fig)

# Daily timeline
section("Daily Timeline", "Messages per day")
daily = helper.daily_timeline(selected_user, df)
with st.container(border=True):
    fig, ax = new_fig(9, 3.6)
    ax.plot(daily['only_date'], daily['message'], color=CYAN, lw=1.6)
    ax.fill_between(daily['only_date'], daily['message'], color=CYAN, alpha=.15)
    plt.xticks(rotation=45, ha="right")
    show(fig)

# Activity map
section("Activity Map", "Your busiest days and months")
col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.caption("Most busy day")
        busy_day = helper.week_activity_map(selected_user, df)
        fig, ax = new_fig()
        ax.bar(busy_day.index, busy_day.values, color=PURPLE, width=.65)
        plt.xticks(rotation=45, ha="right")
        show(fig)
with col2:
    with st.container(border=True):
        st.caption("Most busy month")
        busy_month = helper.month_activity_map(selected_user, df)
        fig, ax = new_fig()
        ax.bar(busy_month.index, busy_month.values, color=AMBER, width=.65)
        plt.xticks(rotation=45, ha="right")
        show(fig)

# Heatmap
section("Weekly Activity Map", "When the conversation peaks, by day and hour")
user_heatmap = helper.activity_heatmap(selected_user, df)
with st.container(border=True):
    fig, ax = new_fig(10, 4)
    sns.heatmap(user_heatmap, cmap="magma", ax=ax, linewidths=.4, linecolor=BG,
                cbar_kws={"shrink": .8})
    ax.grid(False)
    ax.set_xlabel("")
    ax.set_ylabel("")
    show(fig)

# Busiest users
if selected_user == 'Overall':
    section("Most Busy Users", "Who drives the conversation")
    x, new_df = helper.most_bust_users(df)
    col1, col2 = st.columns([3, 2])
    with col1:
        with st.container(border=True):
            fig, ax = new_fig()
            ax.bar(x.index, x.values, color=PINK, width=.65)
            plt.xticks(rotation=45, ha="right")
            show(fig)
    with col2:
        with st.container(border=True):
            st.dataframe(new_df, hide_index=True)

# Word cloud + common words
section("Word Cloud", "The words you use the most")
df_wc = helper.create_wordcloud(selected_user, df)
with st.container(border=True):
    fig, ax = new_fig(6, 6)
    ax.imshow(df_wc)
    ax.axis("off")
    show(fig)

section("Most Common Words", "Top 20, stop-words removed")
most_common_df = helper.most_common_words(selected_user, df)
with st.container(border=True):
    fig, ax = new_fig(8, 5.5)
    ax.barh(most_common_df[0], most_common_df[1], color=GREEN)
    ax.invert_yaxis()
    show(fig)

# Emoji analysis
section("Emoji Analysis", "Your emotional fingerprint")
emoji_df = helper.emoji_helper(selected_user, df)
if emoji_df.empty:
    st.info("No emojis were sent in the chat.")
else:
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.dataframe(emoji_df, hide_index=True)
    with col2:
        with st.container(border=True):
            fig, ax = new_fig(5, 5)
            ax.pie(emoji_df['Count'].head(), labels=emoji_df['Emoji'].head(), autopct="%0.1f%%",
                   colors=[PURPLE, CYAN, PINK, AMBER, GREEN], textprops={"color": TEXT},
                   wedgeprops={"edgecolor": BG, "linewidth": 2})
            show(fig)
