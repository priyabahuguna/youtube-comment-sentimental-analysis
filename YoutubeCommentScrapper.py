from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd
import csv
# Replace with your own API key
DEVELOPER_KEY = "AIzaSyCoyJvWQABOhTIYNlhNO93uJZPRfiBu6T8"
YOUTUBE_API_SERVICE_NAME = 'youtube'
YOUTUBE_API_VERSION = 'v3'

# Initialize YouTube API client
youtube = build(YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=DEVELOPER_KEY)

def get_channel_id(video_id):
    """Retrieve the channel ID for a given video."""
    try:
        response = youtube.videos().list(part='snippet', id=video_id).execute()
        channel_id = response['items'][0]['snippet']['channelId']
        return channel_id
    except HttpError as error:
        print(f'An error occurred while retrieving the channel ID: {error}')
        return None
def save_video_comments_to_csv(video_id):
    # Retrieve comments for the specified video using the comments().list() method
    comments = []
    results = youtube.commentThreads().list(
        part='snippet',
        videoId=video_id,
        textFormat='plainText'
    ).execute()
    
    # Extract the text content of each comment and add it to the comments list
    while results:
        for item in results['items']:
            comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
            username = item['snippet']['topLevelComment']['snippet']['authorDisplayName']
            comments.append([username,comment])
        if 'nextPageToken' in results:
            nextPage = results['nextPageToken']
            results = youtube.commentThreads().list(
                part='snippet',
                videoId=video_id,
                textFormat='plainText',
                pageToken=nextPage
            ).execute()
        else:
            break
    
    # Save the comments to a CSV file with the video ID as the filename
    filename = video_id + '.csv'
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Username','Comment'])
        for comment in comments:
            writer.writerow([comment[0],comment[1]])
            
    return filename
            
def get_video_stats(video_id):
    try:
        response = youtube.videos().list(
            part='statistics',
            id=video_id
        ).execute()

        return response['items'][0]['statistics']

    except HttpError as error:
        print(f'An error occurred: {error}')
        return None
    
    
def get_channel_info(channel_id):
    try:
        # Fetch channel details from YouTube API
        response = youtube.channels().list(
            part='snippet,statistics,brandingSettings',
            id=channel_id
        ).execute()

        # Ensure the response has items and the necessary fields
        if not response.get('items'):
            print("No channel information found.")
            return None
        
        channel_data = response['items'][0]

        # Extract necessary details safely
        channel_title = channel_data['snippet'].get('title', 'No Title Available')
        video_count = channel_data['statistics'].get('videoCount', 'No Video Count Available')
        channel_logo_url = channel_data['snippet']['thumbnails'].get('high', {}).get('url', 'default_logo_url_here')
        channel_created_date = channel_data['snippet'].get('publishedAt', 'No Creation Date Available')
        subscriber_count = channel_data['statistics'].get('subscriberCount', 'No Subscriber Count Available')
        channel_description = channel_data['snippet'].get('description', 'No Description Available')

        # Return the channel information as a dictionary
        channel_info = {
            'channel_title': channel_title,
            'video_count': video_count,
            'channel_logo_url': channel_logo_url,
            'channel_created_date': channel_created_date,
            'subscriber_count': subscriber_count,
            'channel_description': channel_description
        }

        return channel_info

    except HttpError as error:
        print(f'An error occurred while fetching channel info: {error}')
        return None


    
def get_video_stats(video_id):
    try:
        response = youtube.videos().list(
            part='statistics',
            id=video_id
        ).execute()

        return response['items'][0]['statistics']

    except HttpError as error:
        print(f'An error occurred: {error}')
        return None
    
    
       