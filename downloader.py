"""Single song (mp3) and single video (mp4) downloads."""

import os
import shutil

import yt_dlp

from config import DOWNLOAD_DIR, MP3_POSTPROCESSORS, RELIABILITY_OPTIONS
from utils import (
    ask_video_quality,
    build_format,
    estimate_size,
    format_duration,
    format_size,
    is_valid_url,
    progress_hook,
)


def download_song(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    options = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(
            DOWNLOAD_DIR,
            "%(title)s.%(ext)s"
        ),
        "noplaylist": True,
        "quiet": False,
        "postprocessors": MP3_POSTPROCESSORS,
    }

    try:
        print("\nDownloading audio...")

        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)

            filename = ydl.prepare_filename(info)
            mp3_file = os.path.splitext(filename)[0] + ".mp3"

            print("\nDownload completed!")
            print("Song:", info.get("title"))
            print("Saved at:", mp3_file)

    except Exception as e:
        print("Download error:", e)


def download_video_from_url(url):
    """Download any single YouTube video (short or several hours long)."""
    url = url.strip()

    if not is_valid_url(url):
        print("Please paste a valid link starting with http:// or https://")
        return

    quality_label, max_height = ask_video_quality()

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    options = {
        "format": build_format(max_height),

        # Title is cut at 150 chars (avoids Windows path-length errors);
        # the video id keeps names unique.
        "outtmpl": os.path.join(
            DOWNLOAD_DIR,
            "%(title).150s [%(id)s].%(ext)s"
        ),
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
        "progress_hooks": [progress_hook],
        **RELIABILITY_OPTIONS,
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            print("\nFetching video details...")
            info = ydl.extract_info(url, download=False)

            if info.get("_type") == "playlist":
                print("This is a playlist link. Use option 3 for playlists.")
                return

            if info.get("is_live"):
                print("This video is live right now. Try again after the stream ends.")
                return

            size = estimate_size(info)

            print(f"\nTitle   : {info.get('title')}")
            print(f"Channel : {info.get('uploader', 'Unknown')}")
            print(f"Length  : {format_duration(info.get('duration'))}")
            print(f"Quality : {quality_label}")
            print(f"Size    : {'~' + format_size(size) if size else 'Unknown'}")

            if size:
                free = shutil.disk_usage(DOWNLOAD_DIR).free

                # Video and audio download separately, then get merged,
                # so roughly double the space is needed at that moment.
                if free < size * 2:
                    print(
                        f"\nWarning: only {format_size(free)} free on disk, "
                        f"but merging may need ~{format_size(size * 2)}."
                    )

            if input("\nStart download? (y/n): ").strip().lower() != "y":
                print("Cancelled.")
                return

            print("\nDownloading video... (Ctrl+C to pause)")
            ydl.download([url])

            filename = ydl.prepare_filename(info)
            final_file = os.path.splitext(filename)[0] + ".mp4"

        print("\nDownload completed!")
        print("Title:", info.get("title"))
        print("Saved at:", final_file)

    except KeyboardInterrupt:
        print(
            "\n\nDownload paused. Run it again with the same link "
            "and quality to resume."
        )

    except Exception as e:
        print("Download error:", e)


def download_video(video_id):
    download_video_from_url(f"https://www.youtube.com/watch?v={video_id}")
