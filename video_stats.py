import requests
import json
import os
from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")  # Load environment variables from .env file

API_KEY = os.getenv("API_KEY")
CHANNEL_HANDLER = "MrBeast"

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
    


if __name__ == "__main__":
    get_playlistId()
