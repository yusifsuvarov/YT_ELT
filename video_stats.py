import requests
import json

API_KEY = "AIzaSyClWDiUct_p85ozIKNC1MOJpifA3lSjwm8"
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

def get_videos_data(playlistId):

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
    

if __name__ == "__main__":
    playlistid = get_playlist_id()
    print(get_videos_data(playlistid))
    