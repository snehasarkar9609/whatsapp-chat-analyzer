import re
import emoji
import pandas as pd
from collections import Counter
from wordcloud import WordCloud


def fetch_stats(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(message.split())

    num_media = df['message'].str.contains(
        '<Media omitted>',
        case=False,
        na=False
    ).sum()

    url_pattern = r'(https?://\S+)'
    num_links = sum(len(re.findall(url_pattern, msg)) for msg in df['message'])

    return num_messages, len(words), num_media, num_links


def sticker_count(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    return df['message'].str.contains(
        '<Media omitted>',
        case=False,
        na=False
    ).sum()


def most_busy_user(df):
    busy = df['user'].value_counts().head()

    percent_df = round(
        (df['user'].value_counts() / df.shape[0]) * 100, 2
    ).reset_index()

    percent_df.columns = ['User', 'Percentage']
    return busy, percent_df


def create_wordcloud(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    temp = df[~df['message'].str.contains(
        '<Media omitted>',
        case=False,
        na=False
    )]

    text = temp['message'].str.cat(sep=" ")

    wc = WordCloud(
        width=1200,
        height=600,
        background_color="white",
        min_font_size=10
    )

    return wc.generate(text)


def emoji_helper(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        for ch in message:
            if ch in emoji.EMOJI_DATA:
                emojis.append(ch)

    return Counter(emojis).most_common(10)


def most_common_words(selected_user, df):
    stop_words = {
        'hai','haan','ha','ho','ka','ki','ke','the','is','are','to','and',
        'in','of','for','on','with','this','that','it','at','be','was'
    }

    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    temp = df[~df['message'].str.contains(
        '<Media omitted>',
        case=False,
        na=False
    )]

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if word.isalpha() and word not in stop_words:
                words.append(word)

    return pd.DataFrame(
        Counter(words).most_common(20),
        columns=['Word', 'Count']
    )


def monthly_timeline(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    timeline = (
        df.groupby(['year', 'month_num', 'month'])
        .count()['message']
        .reset_index()
    )

    timeline['time'] = timeline['month'] + "-" + timeline['year'].astype(str)
    return timeline

def daily_timeline(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]
    daily_timeline = df.groupby('only_date').count()['message'].reset_index()
    return daily_timeline

def week_activity_map(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()

def month_activity_map(selected_user,df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()

def add_period_column(df):
    df = df.copy()
    df['period'] = df['hour'].apply(
        lambda x: f"{x:02d}-{(x+1)%24:02d}"
    )
    return df


def activity_heatmap(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    df = add_period_column(df)

    heatmap_df = df.pivot_table(
        index='day_name',
        columns='period',
        values='message',
        aggfunc='count'
    ).fillna(0)

    return heatmap_df

def hourly_activity_map(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    return df['hour'].value_counts().sort_index()

def yearly_timeline(selected_user, df):
    if selected_user != "Overall":
        df = df[df['user'] == selected_user]

    yearly = df.groupby('year').count()['message'].reset_index()
    return yearly
