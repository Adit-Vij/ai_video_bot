"""YouTube authentication and video upload."""

import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import google.auth.transport.requests


SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]


def authenticate_youtube():
    """Authenticate with YouTube API using OAuth."""
    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:

        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json",
            SCOPES
        )

        creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("youtube", "v3", credentials=creds)


def upload_video(video_path, title, description, tags):
    """Upload video to YouTube."""
    print("[+] Uploading to YouTube...")

    youtube = authenticate_youtube()

    request_body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": [t.strip() for t in tags.split(",")],
            "categoryId": "28"  # Science & Tech
        },
        "status": {
            "privacyStatus": "unlisted"
        }
    }

    media = MediaFileUpload(
        video_path,
        chunksize=-1,
        resumable=True
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media
    )

    response = None

    while response is None:

        status, response = request.next_chunk()

        if status:
            print(f"[+] Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]

    print(f"[✓] Video uploaded: https://youtu.be/{video_id}")

    return youtube, video_id


def upload_thumbnail(youtube, video_id, thumbnail_path):
    """Upload thumbnail to YouTube video."""
    print("[+] Uploading thumbnail...")

    youtube.thumbnails().set(
        videoId=video_id,
        media_body=thumbnail_path
    ).execute()

    print("[✓] Thumbnail uploaded")


def upload_captions(youtube, video_id, srt_path):
    """Upload SRT subtitles to YouTube video."""
    print("[+] Uploading subtitles...")

    body = {
        "snippet": {
            "videoId": video_id,
            "language": "en",
            "name": "English",
            "isDraft": False
        }
    }

    media = MediaFileUpload(
        srt_path,
        mimetype="application/x-subrip",
        resumable=True
    )

    youtube.captions().insert(
        part="snippet",
        body=body,
        media_body=media
    ).execute()

    print("[✓] Subtitles uploaded")
