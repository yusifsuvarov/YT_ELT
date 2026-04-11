import requests
import json
from datetime import date

import os
from dotenv import load_dotenv

load_dotenv(dotenv_path = "./.env")

API_KEY = os.getenv("API_KEY")
CHANNEL_HANDLE = "IShowSpeed"

def get_playlist_id():

    try:
        url = f"https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle={CHANNEL_HANDLE}&key={API_KEY}"

        response = requests.get(url)

        response.raise_for_status()

        data = response.json()

        return data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    
    except requests.exceptions.RequestException as e:
        raise e

def get_video_ids(playlistId):

    pageToken = None

    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={playlistId}&key={API_KEY}"

    video_ids = []

    while True:

        url = base_url

        if pageToken:
            url += f"&pageToken={pageToken}"

        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        for item in data.get("items", []):
            video_id = item["contentDetails"]["videoId"]
            video_ids.append(video_id)

        pageToken = data.get("nextPageToken")

        if not pageToken:
            break

    return video_ids

def extract_video_data(all_video_ids, maxResults):

    extracted_data = []

    def batch_list(video_id_lst, batch_size):
        for video_id in range(0, len(video_id_lst), batch_size):
            yield video_id_lst[video_id : video_id + batch_size]

    try:

        for batch in batch_list(all_video_ids, maxResults):
            video_ids_str = ",".join(batch)
        

            url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=statistics&part=snippet&id={video_ids_str}&key={API_KEY}"

            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            for item in data.get("items", []):

                video_data = {
                    "title": item["snippet"].get("title"),
                    "publishedAt": item["snippet"].get("publishedAt"),
                    "duration": item["contentDetails"].get("duration"),
                    "viewCount": item["statistics"].get("viewCount", 0),
                    "likeCount": item["statistics"].get("likeCount", 0),
                    "commentCount": item["statistics"].get("commentCount", 0)
                }

                extracted_data.append(video_data)

    except requests.exceptions.RequestException as e:
        raise e

    return extracted_data

def save_to_json(data):
    file_path = f"./data/iShowSpeed_data_{date.today()}.json"

    with open(file_path, "w") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    playlistid = get_playlist_id()
    video_ids = get_video_ids(playlistid)
    data = extract_video_data(video_ids, 50)
    save_to_json(data)
    print(len(video_ids))
    print(len(data))

