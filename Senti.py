import csv 
import re
import pandas as pd
import nltk
nltk.download('vader_lexicon')
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict
import streamlit as st

def extract_video_id(youtube_link):
    video_id_regex = r"^(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/watch\?v=|youtu.be\/)([a-zA-Z0-9_-]{11})"
    match = re.search(video_id_regex, youtube_link)
    if match:
        return match.group(1)
    return None

def analyze_sentiment(csv_file):
    sid = SentimentIntensityAnalyzer()
    comments = []
    with open(csv_file, 'r', encoding='utf-8-sig') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            comments.append(row)
    
    sentiment_results = {'num_neutral': 0, 'num_positive': 0, 'num_negative': 0, 'comments': comments}
    for row in comments:
        comment = row['Comment']
        sentiment_scores = sid.polarity_scores(comment)
        if sentiment_scores['compound'] == 0.0:
            sentiment_results['num_neutral'] += 1
        elif sentiment_scores['compound'] > 0.0:
            sentiment_results['num_positive'] += 1
        else:
            sentiment_results['num_negative'] += 1
    return sentiment_results

def analyze_readability(comments):
    results = []
    for comment in comments:
        text = comment['Comment']
        score = flesch_kincaid_grade_level(text)
        if score < 5:
            complexity = 'Easy'
        elif 5 <= score < 10:
            complexity = 'Medium'
        else:
            complexity = 'Hard'
        results.append({**comment, 'Complexity': complexity})
    return results

def flesch_kincaid_grade_level(text):
    sentences = text.count('.') + text.count('!') + text.count('?')
    words = len(text.split())
    syllables = sum([count_syllables(word) for word in text.split()])
    if sentences == 0 or words == 0:
        return 0
    return 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59

def count_syllables(word):
    word = word.lower()
    syllable_count = 0
    vowels = "aeiouy"
    if word[0] in vowels:
        syllable_count += 1
    for index in range(1, len(word)):
        if word[index] in vowels and word[index - 1] not in vowels:
            syllable_count += 1
    if word.endswith("e"):
        syllable_count -= 1
    return max(1, syllable_count)

def aggregate_complexity(comments):
    complexity_counts = {'Easy': 0, 'Medium': 0, 'Hard': 0}
    user_complexities = {}
    for comment in comments:
        username = comment['Username']
        complexity = comment['Complexity']
        user_complexities.setdefault(username, {'Easy': 0, 'Medium': 0, 'Hard': 0})
        user_complexities[username][complexity] += 1
        complexity_counts[complexity] += 1
    return user_complexities, complexity_counts

def classify_user_level(user_complexities):
    user_levels = {}
    for user, levels in user_complexities.items():
        easy = levels['Easy']
        medium = levels['Medium']
        hard = levels['Hard']
        
        if hard > medium + easy:
            user_levels[user] = 'Hard'
        elif medium >= easy:
            user_levels[user] = 'Medium'
        else:
            user_levels[user] = 'Easy'
    return user_levels

def bar_chart(csv_file: str) -> None:
    results = analyze_sentiment(csv_file)
    df = pd.DataFrame({
        'Sentiment': ['Positive', 'Negative', 'Neutral'],
        'Number of Comments': [results['num_positive'], results['num_negative'], results['num_neutral']]
    })
    fig = px.bar(df, x='Sentiment', y='Number of Comments', color='Sentiment',
                 color_discrete_sequence=['#87CEFA', '#FFA07A', '#D3D3D3'],
                 title='Sentiment Analysis Results')
    fig.update_layout(title_font=dict(size=20))
    st.plotly_chart(fig, use_container_width=True)

def plot_sentiment(csv_file: str) -> None:
    results = analyze_sentiment(csv_file)
    labels = ['Neutral', 'Positive', 'Negative']
    values = [results['num_neutral'], results['num_positive'], results['num_negative']]
    colors = ['yellow', 'green', 'red']
    fig = go.Figure(data=[go.Pie(labels=labels, values=values, textinfo='label+percent',
                                   marker=dict(colors=colors))])
    fig.update_layout(title={'text': 'Sentiment Analysis Results', 'font': {'size': 20, 'family': 'Arial', 'color': 'grey'},
                              'x': 0.5, 'y': 0.9},
                      font=dict(size=14))
    st.plotly_chart(fig)