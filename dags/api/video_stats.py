import requests
import json
# import os
# from dotenv import load_dotenv
from datetime import date
from airflow.decorators import task
from airflow.models import Variable

#load_dotenv(dotenv_path=".env")  # Load environment variables from .env file

API_KEY = Variable.get("API_KEY")
CHANNEL_HANDLER = Variable.get("CHANNEL_HANDLE")
maxResults = 50

@task
def get_playlistId():
    try:
        url = (
            "https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle="
            + CHANNEL_HANDLER
            + "&key="
            + API_KEY
        )
        response = requests.get(url)
        response.raise_for_status()  # Check if the request was successful
        data = response.json()
        #print(json.dumps(data, indent=4))

        channel_items = data["items"][0]
        channel_playlistId = channel_items["contentDetails"]["relatedPlaylists"]["uploads"]
        print(channel_playlistId)

        return channel_playlistId
    except requests.RequestException as e:
        print(f"Request failed: {e}")
    
@task
def get_video_ids(playlistId):
    video_ids =[]
    pageToken = None
    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults={maxResults}&playlistId={playlistId}&key={API_KEY}"
    try:
        while True:
            url = base_url
            if pageToken:
                url += f"&pageToken={pageToken}"
            response = requests.get(url)
            response.raise_for_status()  # Check if the request was successful
            data = response.json()
            #print(json.dumps(data, indent=4))

            for item in data.get("items", []):
                video_id = item["contentDetails"]["videoId"]
                video_ids.append(video_id)

            pageToken = data.get("nextPageToken")
            if not pageToken:
                break

        return video_ids
    except requests.RequestException as e:
        raise e
    
@task
def extract_video_stats(video_ids):
    extracted_data = []

    def batch_video_ids(video_ids, batch_size):
        for i in range(0, len(video_ids), batch_size):
            yield video_ids[i:i + batch_size]

    try:
        for batch in batch_video_ids(video_ids, maxResults):
            ids = ",".join(batch)
            url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=snippet&part=statistics&id={ids}&key={API_KEY}"
        
            response = requests.get(url)
            response.raise_for_status()  # Check if the request was successful
            data = response.json()
            #print(json.dumps(data, indent=4))

            for item in data.get("items", []):
                video_id = item["id"]
                snippet = item["snippet"]
                statistics = item["statistics"]
                contentDetails = item["contentDetails"]
                video_data = {
                    "video_Id": video_id,
                    "title": snippet["title"],
                    "publishedAt": snippet["publishedAt"],
                    "duration": contentDetails["duration"],
                    "viewCount": statistics.get("viewCount", 0),
                    "likeCount": statistics.get("likeCount", 0),
                    "commentCount": statistics.get("commentCount", 0),
                }
                extracted_data.append(video_data)
        return extracted_data

    except requests.RequestException as e:
            print(f"Request failed: {e}")
@task    
def save_to_json(extracted_data):
    file_path = f"./data/YT_dataa-{date.today()}.json"
    with open(file_path, "w", encoding="utf-8") as json_file:
        json.dump(extracted_data, json_file, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    playlistId = get_playlistId()
    video_ids = get_video_ids(playlistId)
    video_stats = extract_video_stats(video_ids)
    save_to_json(video_stats)
   
