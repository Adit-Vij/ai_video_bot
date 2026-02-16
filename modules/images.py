"""Image fetching and management from Pexels."""

import os
import requests
from config import PEXELS_API_KEY

IMAGE_DIR = "output/images"
os.makedirs(IMAGE_DIR, exist_ok=True)


def download_image(url, path):
    """Download an image from URL to local path."""
    r = requests.get(url, timeout=30)

    if r.status_code == 200:
        with open(path, "wb") as f:
            f.write(r.content)
        return True

    return False


def fetch_images(query, topic, section, count=2):
    """Fetch images from Pexels API based on query."""
    headers = {"Authorization": PEXELS_API_KEY}

    params = {
        "query": query,
        "per_page": count,
        "orientation": "landscape"
    }

    r = requests.get(
        "https://api.pexels.com/v1/search",
        headers=headers,
        params=params
    )

    if r.status_code != 200:
        return []

    data = r.json()

    name = topic.replace(" ", "_").lower()

    paths = []

    for i, photo in enumerate(data["photos"]):

        url = photo["src"]["large"]

        fname = f"{name}_{section}_{i}.jpg"

        path = f"{IMAGE_DIR}/{fname}"

        if download_image(url, path):
            paths.append(fname)

    return paths


def rank_images(images):
    """Rank and order images."""
    print("[+] Local ranking")
    return sorted(images)
