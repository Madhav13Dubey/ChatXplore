import streamlit as st
import preprocessor, helper
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="ChatXplore", page_icon="💬", layout="wide")

# ---------- Design tokens (single source of truth) ----------
BG, SURFACE, BORDER = "#f6f7f9", "#ffffff", "#e4e7ec"
TEXT, MUTED = "#101828", "#667085"
ACCENT = "#2b4a8b"            # restrained navy: primary actions + primary data series
SERIES = ["#2b4a8b", "#3c8d93", "#b9822f", "#a8506a", "#4d8a5f"]   # categorical, muted

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

:root {{ --bg:{BG}; --surface:{SURFACE}; --border:{BORDER}; --text:{TEXT}; --muted:{MUTED}; --accent:{ACCENT};
        --radius:8px; --shadow:0 1px 2px rgba(16,24,40,.05); }}
html, body, .stApp, [class*="css"] {{ font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }}
.stApp {{ background: var(--bg); color: var(--text); }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
.block-container {{ padding: 2rem 2.5rem 3rem; max-width: 1180px; }}

/* typography scale: 28 / 18 / 14 / 12 */
h1, h2, h3 {{ color: var(--text); letter-spacing: -.01em; }}
.page-title {{ font-size: 1.75rem; font-weight: 600; line-height: 1.25; margin: 0; }}
.page-sub {{ color: var(--muted); font-size: .95rem; line-height: 1.55; margin: .35rem 0 1.5rem; max-width: 62ch; }}
.section-title {{ font-size: 1.1rem; font-weight: 600; margin: 0 0 .15rem; }}
.section-sub {{ color: var(--muted); font-size: .85rem; margin: 0 0 .9rem; }}
.eyebrow {{ color: var(--muted); font-size: .75rem; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: var(--surface); border-right: 1px solid var(--border); }}
.brand {{ font-size: 1.05rem; font-weight: 600; margin-bottom: .25rem; }}
.side-note {{ color: var(--muted); font-size: .8rem; line-height: 1.5; margin-bottom: 1rem; }}

/* panels */
.panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
  box-shadow: var(--shadow); padding: 1.25rem 1.4rem; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: var(--surface); border: 1px solid var(--border) !important;
  border-radius: var(--radius) !important; box-shadow: var(--shadow); }}

/* landing: steps + capabilities */
.steps {{ list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; }}
.steps li {{ border-top: 2px solid var(--accent); padding-top: .8rem; }}
.steps li > b {{ display:block; font-size: .95rem; margin-bottom: .25rem; }}
.steps span {{ color: var(--muted); font-size: .85rem; line-height: 1.5; }}
.caps {{ margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(2, 1fr); gap: .6rem 2rem; }}
.caps li {{ font-size: .9rem; padding: .55rem 0; border-bottom: 1px solid var(--border); }}
.caps li span {{ color: var(--muted); }}
@media (max-width: 760px) {{ .steps, .caps {{ grid-template-columns: 1fr; }} .block-container {{ padding: 1.25rem 1rem; }} }}

/* metrics (native st.metric, restyled) */
[data-testid="stMetric"] {{ padding: .35rem .25rem; }}
[data-testid="stMetricLabel"] p {{ color: var(--muted); font-size: .8rem; font-weight: 500; }}
[data-testid="stMetricValue"] {{ font-size: 1.75rem; font-weight: 600; font-variant-numeric: tabular-nums; }}

/* tabs */
.stTabs [data-baseweb="tab-list"] {{ gap: 1.5rem; border-bottom: 1px solid var(--border); }}
.stTabs [data-baseweb="tab"] {{ padding: .6rem 0; color: var(--muted); font-weight: 500; }}
.stTabs [aria-selected="true"] {{ color: var(--text); }}
.stTabs [data-baseweb="tab-highlight"] {{ background: var(--accent); height: 2px; }}

/* inputs + buttons: solid, one radius, clear focus state */
.stButton > button {{ width: 100%; border-radius: var(--radius); font-weight: 500; box-shadow: var(--shadow); }}
.stButton > button[kind="primary"] {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
.stButton > button[kind="primary"]:hover {{ background: #223c72; border-color: #223c72; color:#fff; }}
.stButton > button:focus-visible, [data-baseweb="select"] > div:focus-within {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
[data-testid="stFileUploader"] section {{ background: var(--bg); border: 1px dashed #c4cad4; border-radius: var(--radius); }}
[data-testid="stDataFrame"] {{ border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden; }}
.empty {{ text-align: center; padding: 3.5rem 1rem; color: var(--muted); }}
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


FOOT = '<div class="foot">ChatXplore · Analysis runs locally; your chat never leaves this device.</div>'

# ---------- Sidebar ----------
st.sidebar.markdown('<div class="brand">ChatXplore</div>', unsafe_allow_html=True)
st.sidebar.markdown('<p class="side-note">Upload an exported WhatsApp chat (<b>.txt</b>, not the zip).</p>',
                    unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader("Chat file", type=["txt"], label_visibility="collapsed")


# ---------- Landing ----------
def landing():
    st.markdown("""
    <p class="eyebrow">WhatsApp chat analytics</p>
    <h1 class="page-title">Understand how your conversations work</h1>
    <p class="page-sub">Upload a chat export to see message volume, activity patterns, top contributors,
    common words and emoji usage. Everything is computed locally.</p>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
      <ol class="steps">
        <li><b>1. Export</b><span>In WhatsApp open the chat, then ⋮ → More → Export chat → Without media.</span></li>
        <li><b>2. Extract</b><span>Unzip the download and keep the <b>.txt</b> file.</span></li>
        <li><b>3. Analyze</b><span>Upload the file in the sidebar, choose a person and run the analysis.</span></li>
      </ol>
    </div>
    <p class="section-title" style="margin-top:2rem">What you get</p>
    <ul class="caps">
      <li>Summary metrics <span>messages, words, media, links</span></li>
      <li>Timelines <span>monthly and daily volume</span></li>
      <li>Activity <span>busiest days, months and hours</span></li>
      <li>Contributors <span>share of messages per person</span></li>
      <li>Language <span>word cloud and top words</span></li>
      <li>Emoji <span>frequency and distribution</span></li>
    </ul>
    """, unsafe_allow_html=True)


if uploaded_file is None:
    landing()
    st.markdown(FOOT, unsafe_allow_html=True)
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
run = st.sidebar.button("Show analysis", type="primary")

if not run:
    st.markdown('<div class="empty"><b>File loaded</b>Select a person (or Overall) in the sidebar, '
                'then choose Show analysis.</div>', unsafe_allow_html=True)
    st.stop()

# ---------- Dashboard ----------
num_messages, words, num_media_message, num_links = helper.fetch_stats(selected_user, df)

st.markdown(f'<h1 class="page-title">{selected_user}</h1>'
            f'<p class="page-sub">Chat analysis · {df["only_date"].min()} to {df["only_date"].max()}</p>',
            unsafe_allow_html=True)

with st.container(border=True):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Messages", f"{num_messages:,}")
    c2.metric("Words", f"{words:,}")
    c3.metric("Media shared", f"{num_media_message:,}")
    c4.metric("Links shared", f"{num_links:,}")

st.write("")
tab_time, tab_activity, tab_lang, tab_emoji = st.tabs(["Timelines", "Activity", "Language", "Emoji"])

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
            ax.bar(busy_month.index, busy_month.values, color=SERIES[0], width=.6)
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
                ax.bar(x.index, x.values, color=SERIES[0], width=.6)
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
            fig, ax = new_fig(5, 5)
            ax.barh(most_common_df[0], most_common_df[1], color=SERIES[0])
            ax.invert_yaxis()
            show(fig)

with tab_emoji:
    section("Emoji usage", "Frequency and share of the top five")
    emoji_df = helper.emoji_helper(selected_user, df)
    if emoji_df.empty:
        st.info("No emojis were sent in the chat.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(emoji_df, hide_index=True)
        with col2:
            with st.container(border=True):
                fig, ax = new_fig(4.5, 4.5)
                ax.pie(emoji_df['Count'].head(), labels=emoji_df['Emoji'].head(), autopct="%0.1f%%",
                       colors=SERIES, textprops={"color": TEXT},
                       wedgeprops={"edgecolor": SURFACE, "linewidth": 2})
                show(fig)

st.markdown(FOOT, unsafe_allow_html=True)
