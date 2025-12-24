import streamlit as st
import preprocesser
import helper
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="WhatsApp Chat Analyzer",
    page_icon="💬",
    layout="wide"
)

# ---------------- THEME TOGGLE ----------------
theme = st.sidebar.radio("🎨 Theme", ["Light Mode ☀️", "Dark Mode 🌙"])

if theme == "Dark Mode 🌙":
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
            color: white;
        }

        /* FIX METRIC COLORS */
        div[data-testid="metric-container"] {
            background: rgba(255,255,255,0.08);
            border-radius: 16px;
            padding: 15px;
            box-shadow: 0 8px 20px rgba(0,0,0,0.4);
        }

        div[data-testid="metric-container"] * {
            color: #ffffff !important;
        }

        </style>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #fdfbfb, #ebedee);
            color: black;
        }

        div[data-testid="metric-container"] {
            background: white;
            border-radius: 16px;
            padding: 15px;
            box-shadow: 0 8px 20px rgba(0,0,0,0.15);
        }
        </style>
    """, unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("💬 WhatsApp Chat Analyzer")
uploaded_file = st.sidebar.file_uploader("📂 Upload WhatsApp Chat File")

# ---------------- MAIN LOGIC ----------------
if uploaded_file:
    data = uploaded_file.read().decode("utf-8", errors="ignore")
    df = preprocesser.preprocess(data)

    # USERS
    user_list = df['user'].unique().tolist()
    for r in ["System", "group_notification", "Group Notification"]:
        if r in user_list:
            user_list.remove(r)

    user_list.sort()
    user_list.insert(0, "Overall")
    selected_user = st.sidebar.selectbox("👤 Analyze Chat For", user_list)

    # ---------------- STATS ----------------
    st.markdown("## 📊 Top Statistics")

    num_messages, num_words, num_media, num_links = helper.fetch_stats(selected_user, df)
    num_stickers = helper.sticker_count(selected_user, df)

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("💬 Messages", num_messages)
    col2.metric("🔤 Words", num_words)
    col3.metric("🖼️ Media", num_media)
    col4.metric("🔗 Links", num_links)
    col5.metric("🧩 Stickers", num_stickers)

    st.divider()

    # ---------------- MONTHLY TIMELINE ----------------
    st.markdown("## 📈 Monthly Timeline")
    timeline = helper.monthly_timeline(selected_user, df)
    fig, ax = plt.subplots()
    ax.plot(timeline['time'], timeline['message'], marker='o', color="#03a9f4")
    plt.xticks(rotation=90)
    st.pyplot(fig)

    # ---------------- DAILY TIMELINE ----------------
    st.markdown("## 📅 Daily Timeline")
    daily = helper.daily_timeline(selected_user, df)
    fig, ax = plt.subplots()
    ax.plot(daily['only_date'], daily['message'], color="#4caf50")
    plt.xticks(rotation=90)
    st.pyplot(fig)

    st.divider()

    # ---------------- ACTIVITY MAP ----------------
    st.markdown("## 🗺️ Activity Map")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📆 Busy Days")
        busy_day = helper.week_activity_map(selected_user, df)
        fig, ax = plt.subplots()
        ax.bar(busy_day.index, busy_day.values, color="#ff9800")
        plt.xticks(rotation=45)
        st.pyplot(fig)

    with col2:
        st.subheader("🗓️ Busy Months")
        busy_month = helper.month_activity_map(selected_user, df)
        fig, ax = plt.subplots()
        ax.bar(busy_month.index, busy_month.values, color="#9c27b0")
        plt.xticks(rotation=45)
        st.pyplot(fig)

    # ---------------- HEATMAP ----------------
    st.markdown("## 🔥 Activity Heatmap")
    heatmap = helper.activity_heatmap(selected_user, df)
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.heatmap(heatmap, cmap="coolwarm", ax=ax)
    st.pyplot(fig)

    st.divider()

    # ---------------- BUSY USERS ----------------
    if selected_user == "Overall":
        st.markdown("## ⭐ Most Busy Users")
        busy, percent_df = helper.most_busy_user(df)

        col1, col2 = st.columns(2)
        with col1:
            fig, ax = plt.subplots()
            ax.bar(busy.index, busy.values, color="#e91e63")
            plt.xticks(rotation=45)
            st.pyplot(fig)

        with col2:
            st.dataframe(percent_df, use_container_width=True)

    # ---------------- WORD CLOUD ----------------
    st.markdown("## ☁️ Word Cloud")
    wc = helper.create_wordcloud(selected_user, df)
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.imshow(wc)
    ax.axis("off")
    st.pyplot(fig)

    # ---------------- EMOJI ANALYSIS ----------------
    st.markdown("## 😄 Emoji Analysis")
    emoji_data = helper.emoji_helper(selected_user, df)

    if emoji_data:
        emoji_df = pd.DataFrame(emoji_data, columns=["Emoji", "Count"])
        col1, col2 = st.columns(2)

        with col1:
            st.dataframe(emoji_df)

        with col2:
            st.bar_chart(emoji_df.set_index("Emoji"))

    # ---------------- COMMON WORDS ----------------
    st.markdown("## 🔤 Most Common Words")
    common_df = helper.most_common_words(selected_user, df)

    col1, col2 = st.columns(2)
    with col1:
        fig, ax = plt.subplots()
        ax.bar(common_df['Word'], common_df['Count'], color="#03a9f4")
        plt.xticks(rotation=90)
        st.pyplot(fig)

    with col2:
        st.dataframe(common_df, use_container_width=True)
