import re
import math
from urlextract import URLExtract
from wordcloud import WordCloud
extract = URLExtract()
# URLExtract tries ~1,800 domain endings at every character. They all start with "." (or are "localhost"), so only
# try them there: same matches, ~10x faster. Private attribute, so skip the speed-up if a new version drops it.
if getattr(extract, '_tlds_re', None):
    extract._tlds_re = re.compile(r'(?=[.l])(?:' + extract._tlds_re.pattern + ')', extract._tlds_re.flags)
# A URL always has a dot between two non-space characters (or a scheme like ://). Skipping the slow URL
# extractor for every other message gives the same count much faster.
URL_HINT = re.compile(r'\S[.\u3002\uff0e\uff61]\S|://')
# The word cloud only draws ~200 words, so a very large chat is sampled evenly instead of tokenizing every message.
WORDCLOUD_MAX_MESSAGES = 5000
import pandas as pd
from collections import Counter
import emoji

def fetch_stats(selected_user,df):

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # 1. Fetch number of messages
    num_messages = df.shape[0]

    # 2. number of words
    num_words = sum(len(message.split()) for message in df['message'])

    # 3. fetch number of media message
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # 4.  fetch number of links
    num_links = 0
    for message in df['message']:
        if URL_HINT.search(message):
            num_links += len(extract.find_urls(message))

    return  num_messages,num_words,num_media_messages,num_links

    # if selected_user == 'Overall':
    #     # 1. Fetch number of messages
    #     num_messages = df.shape[0]
    #     # 2. number of words
    #     words = []
    #     for message in df['message']:
    #         words.extend(message.split())
    #     return num_messages,len(words)
    # else:
    #     new_df = df[df['user'] == selected_user]
    #     num_messages = new_df.shape[0]
    #     words = []
    #     for message in new_df['message']:
    #         words.extend(message.split())
    #     return num_messages,len(words)               # standard code is written is above #


def most_bust_users(df):
    x = df['user'].value_counts().head()
    # showing the percentage of message delivered by the user by dividing total message counts
    # and roundoff it with 2

    df = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(
        columns={'index': 'name', 'user': 'Percent'})

    return x, df

def create_wordcloud(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    wc = WordCloud(width=500, height=500,min_font_size=10,background_color='white', colormap='ocean')
    messages = df['message']
    if len(messages) > WORDCLOUD_MAX_MESSAGES:
        messages = messages.iloc[::math.ceil(len(messages) / WORDCLOUD_MAX_MESSAGES)]
    df_wc = wc.generate(messages.str.cat(sep=" "))
    return df_wc

def most_common_words(selected_user, df):

    with open('stop_hinglish.txt', 'r') as f:
        stop_words = f.read()

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

        # not showing  grp messages  AND   # not showing media omitted messages
    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    # Count every word once, then run the (substring) stop-word test once per distinct word instead of per occurrence.
    counts = Counter(word for message in temp['message'] for word in message.lower().split())
    kept = Counter({word: n for word, n in counts.items() if word not in stop_words})

    most_common_df = pd.DataFrame(kept.most_common(20))
    return most_common_df

def emoji_helper(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if not c.isascii() and emoji.is_emoji(c)])  # no ASCII char is an emoji

    if not emojis:
        return pd.DataFrame(columns=['Emoji', 'Count'])  # Return an empty DataFrame if no emojis are found

    emoji_df = pd.DataFrame(Counter(emojis).most_common(len(Counter(emojis))), columns=['Emoji', 'Count'])
    return emoji_df


def monthly_timeline(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year','month_num','month']).count()['message'].reset_index()

    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time
    return timeline

def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()

    return daily_timeline

def week_activity_map(selected_user,df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['day_name'].value_counts()

def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    return df['month'].value_counts()

def activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)

    return user_heatmap