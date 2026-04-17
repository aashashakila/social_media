import streamlit as st
import pandas as pd
import re
from textblob import TextBlob
from collections import Counter
import matplotlib.pyplot as plt
from wordcloud import WordCloud

st.set_page_config(page_title="Trend Analyzer", layout="wide")

st.title("📊 Social Media Trend Analyzer + AI Assistant")

# -----------------------------
# LOAD CSV
# -----------------------------
df = pd.read_csv("data1.csv")

# -----------------------------
# AUTO DETECT TEXT COLUMN
# -----------------------------
possible_cols = ["text", "clean_text", "message", "tweet", "content"]

text_col = None
for col in possible_cols:
    if col in df.columns:
        text_col = col
        break

if text_col is None:
    st.error("❌ No valid text column found!")
    st.write("Available columns:", df.columns)
    st.stop()

st.success(f"✅ Using column: {text_col}")

# -----------------------------
# CLEAN TEXT
# -----------------------------
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"[^a-zA-Z# ]", "", text)
    return text

df["Cleaned"] = df[text_col].apply(clean_text)

# -----------------------------
# SENTIMENT
# -----------------------------
def get_sentiment(text):
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0:
        return "Positive"
    elif polarity < 0:
        return "Negative"
    else:
        return "Neutral"

df["Sentiment"] = df["Cleaned"].apply(get_sentiment)

# -----------------------------
# SHOW DATA
# -----------------------------
st.subheader("📄 Dataset Preview")
st.dataframe(df.head())

# -----------------------------
# SENTIMENT CHART
# -----------------------------
st.subheader("📊 Sentiment Analysis")
sentiment_counts = df["Sentiment"].value_counts()
st.bar_chart(sentiment_counts)

# -----------------------------
# TREND DETECTION
# -----------------------------
words = " ".join(df["Cleaned"]).split()
hashtags = [word for word in words if word.startswith("#")]

word_freq = Counter(words)

st.subheader("🔥 Top Trending Words")
st.write(word_freq.most_common(10))

st.subheader("📢 Trending Hashtags")
st.write(Counter(hashtags))

# -----------------------------
# WORD CLOUD
# -----------------------------
st.subheader("☁️ Word Cloud")
wc = WordCloud(width=800, height=400).generate(" ".join(words))
plt.imshow(wc)
plt.axis("off")
st.pyplot(plt)
# -----------------------------
# 🤖 AI ASSISTANT
# -----------------------------
st.subheader("🤖 AI Assistant")

user_query = st.text_input("Ask something:")

if st.button("Ask AI"):
    query = user_query.lower()

    if "trend" in query:
        st.success(f"🔥 Top trends: {word_freq.most_common(5)}")

    elif "hashtag" in query:
        top_tags = Counter(hashtags).most_common(5)
        tags = [tag for tag, count in top_tags]
        st.success(f"📢 Suggested hashtags: {tags}")

    elif "#" in query:
        tag = query.strip()
        count = hashtags.count(tag)

        if count > 0:
            related_words = [word for word in words if tag.replace("#", "") in word]
            top_related = Counter(related_words).most_common(3)

            pos = sentiment_counts.get("Positive", 0)
            neg = sentiment_counts.get("Negative", 0)
            neu = sentiment_counts.get("Neutral", 0)

            st.success(f"""
🔥 {tag} is trending in your dataset!

📊 Total mentions: {count}

📈 Related topics: {top_related}

😊 Sentiment:
Positive: {pos}
Negative: {neg}
Neutral: {neu}
""")
        else:
            st.warning(f"⚠️ {tag} not found in dataset")

    elif "sentiment" in query:
        pos = sentiment_counts.get("Positive", 0)
        neg = sentiment_counts.get("Negative", 0)
        neu = sentiment_counts.get("Neutral", 0)
        st.success(f"😊 Positive: {pos} | 😡 Negative: {neg} | 😐 Neutral: {neu}")

    elif "education" in query:
        st.success(f"📚 Education trends: {word_freq.most_common(5)}")

    elif "politics" in query:
        st.success(f"🏛️ Political trends: {word_freq.most_common(5)}")

    elif "skills" in query:
        st.success(f"💡 Skill trends: {word_freq.most_common(5)}")

    elif "news" in query:
        st.success(f"📰 News trends: {word_freq.most_common(5)}")

    else:
        st.warning("🤖 Ask about trends, hashtags, sentiment, education, politics, or news!")
