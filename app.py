import streamlit as st
import os
import pandas as pd
from Senti import extract_video_id, analyze_sentiment, bar_chart, plot_sentiment, analyze_readability, aggregate_complexity
from YoutubeCommentScrapper import save_video_comments_to_csv, get_channel_info, youtube, get_channel_id, get_video_stats

def delete_non_matching_csv_files(directory_path, video_id):
    for file_name in os.listdir(directory_path):
        if not file_name.endswith('.csv'):
            continue
        if file_name == f'{video_id}.csv':
            continue
        os.remove(os.path.join(directory_path, file_name))

st.set_page_config(page_title='Priya_Bahuguna', page_icon='panda.jpg', initial_sidebar_state='auto')
st.markdown("""
    <style>
        body {
            background-color: #1e1e1e;
            color: #ffffff;
        }
        .sidebar .sidebar-content {
            background-color: #242424;
            color: #ffffff;
        }
        .stButton>button {
            background-color: #007bff;
            color: white;
        }
        .stTextInput>div>input {
            background-color: #3e3e3e;
            color: white;
        }
        .stTextInput>div>label {
            color: white;
        }
    </style>
""", unsafe_allow_html=True)
st.sidebar.title("Sentimental Analysis")
st.sidebar.header("Enter YouTube Link")
youtube_link = st.sidebar.text_input("Link")
directory_path = os.getcwd()
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

if youtube_link:
    video_id = extract_video_id(youtube_link)
    channel_id = get_channel_id(video_id)
    if video_id:
        st.sidebar.write("The video ID is:", video_id)
        csv_file = save_video_comments_to_csv(video_id)
        delete_non_matching_csv_files(directory_path, video_id)
        st.sidebar.write("Comments saved to CSV!")
        st.sidebar.download_button(label="Download Comments", data=open(csv_file, 'rb').read(), file_name=os.path.basename(csv_file), mime="text/csv")
        
        channel_info = get_channel_info(channel_id)
        
        col1, col2 = st.columns(2)

        with col1:
            channel_logo_url = channel_info['channel_logo_url']
            st.image(channel_logo_url, width=250)

        with col2:
            channel_title = channel_info['channel_title']
            st.title(' ')
            st.text("  YouTube Channel Name  ")
            st.title(channel_title)
        
        stats = get_video_stats(video_id)   
        
        st.title("Video Information :")
        col6, col7, col8 = st.columns(3)
        
        with col6:
            st.header("  Total Views  ")
            st.subheader(stats["viewCount"])

        with col7:
            st.header(" Like Count ")
            st.subheader(stats["likeCount"])

        with col8:
            st.header(" Comment Count ")
            st.subheader(stats["commentCount"])
        
        results = analyze_sentiment(csv_file)
        
        col9, col10, col11 = st.columns(3)
        
        with col9:
            st.header("  Positive Comments  ")
            st.subheader(results['num_positive'])

        with col10:
            st.header(" Negative Comments ")
            st.subheader(results['num_negative'])

        with col11:
            st.header(" Neutral Comments ")
            st.subheader(results['num_neutral'])
        
        bar_chart(csv_file)
        plot_sentiment(csv_file)

        # Readability analysis
        comments_data = analyze_readability(results['comments'])
        user_complexities, complexity_counts = aggregate_complexity(comments_data)

        # Display the complexity counts per user
        st.title("Comment Complexity Classification:")
        complexity_table = []
        for user, counts in user_complexities.items():
            complexity_table.append({
                'Username': user,
                'Easy': counts['Easy'],
                'Medium': counts['Medium'],
                'Hard': counts['Hard']
            })
        
        df_complexity = pd.DataFrame(complexity_table)
        st.table(df_complexity)
    