from flask import Flask, render_template, request
import yt_dlp
import os
import json

app = Flask(__name__)

# Folder where downloaded videos will be saved
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# File used to remember downloaded videos
VIDEOS_FILE = "videos.json"

# Load old videos
if os.path.exists(VIDEOS_FILE):
    with open(VIDEOS_FILE, "r", encoding="utf-8") as f:
        videos = json.load(f)
else:
    videos = []


@app.route("/")
def home():
    return render_template("index.html", videos=videos)


@app.route("/download", methods=["POST"])
def download():
    link = request.form.get("link", "").strip()

    if not link:
        return "Please enter a YouTube video link."

    ydl_opts = {
        "outtmpl": os.path.join(
            DOWNLOAD_FOLDER,
            "%(title)s.%(ext)s"
        ),

        # Select an available video + audio format
        # and fall back to a single available format.
        "format": "bv*+ba/b",

        # Merge video and audio into MP4 when possible
        "merge_output_format": "mp4",

        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(link, download=True)

            title = info.get("title", "Downloaded Video")

            video = {
                "title": title,
                "url": link
            }

            videos.append(video)

            with open(VIDEOS_FILE, "w", encoding="utf-8") as f:
                json.dump(videos, f, indent=4, ensure_ascii=False)

        return f"""
        <h2>Download successful!</h2>
        <p>{title}</p>
        <p>Your video was saved in the <b>downloads</b> folder.</p>
        <a href="/">Go back</a>
        """

    except Exception as e:
        return f"""
        <h2>Download failed</h2>
        <p>{str(e)}</p>
        <a href="/">Go back</a>
        """


if __name__ == "__main__":
    app.run(debug=True)