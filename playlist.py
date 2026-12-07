"""Playlist downloads: full playlist or a range (from - to)."""

import os

import yt_dlp

from config import DOWNLOAD_DIR, MP3_POSTPROCESSORS, RELIABILITY_OPTIONS
from utils import (
    ask_number,
    ask_video_quality,
    build_format,
    is_valid_url,
    progress_hook,
)


def fetch_playlist_info(url):
    # extract_flat reads only the video list (no per-video lookups),
    # so even playlists with hundreds of videos load quickly.
    options = {
        "quiet": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        return ydl.extract_info(url, download=False)


def show_playlist_entries(entries, limit=50):
    print()

    for i, entry in enumerate(entries[:limit], start=1):
        title = (entry or {}).get("title") or "Unknown title"
        print(f"{i:>4}. {title}")

    if len(entries) > limit:
        print(f"      ... and {len(entries) - limit} more")


def make_playlist_hook(start, total):
    """Progress hook that also prints a [n/total] header for each video."""
    state = {"last_index": None}

    def hook(d):
        info = d.get("info_dict") or {}
        index = info.get("playlist_index")

        if d["status"] == "downloading" and index and index != state["last_index"]:
            state["last_index"] = index
            print(f"\n\n[{index - start + 1}/{total}] {info.get('title')}")

        progress_hook(d)

    return hook


def ask_range(entries):
    """Step 1: full playlist or a range. Returns (start, end) or None."""
    count = len(entries)

    print("\n1. Download full playlist")
    print("2. Download a range of videos (from - to)")

    mode = input("\nChoose option (default 1): ").strip() or "1"

    if mode == "1":
        return 1, count

    if mode == "2":
        show_playlist_entries(entries)
        print()
        start = ask_number("From video number", 1, count, 1)
        end = ask_number("To video number  ", start, count, count)
        return start, end

    print("Invalid option.")
    return None


def ask_format():
    """Step 2: video or audio. Returns (label, yt-dlp format options) or None."""
    print("\n1. Video (mp4)")
    print("2. Audio only (mp3)")

    kind = input("\nDownload as (default 1): ").strip() or "1"

    if kind == "2":
        return "Audio only (mp3)", {
            "format": "bestaudio/best",
            "postprocessors": MP3_POSTPROCESSORS,
        }

    if kind == "1":
        label, max_height = ask_video_quality()
        return label, {
            "format": build_format(max_height),
            "merge_output_format": "mp4",
        }

    print("Invalid option.")
    return None


def build_options(format_options, start, end):
    selected = end - start + 1

    return {
        **format_options,

        # downloads/<playlist name>/003 - Title [id].mp4
        # The number is the video's position in the playlist.
        # Names are cut short to avoid Windows path-length errors.
        "outtmpl": os.path.join(
            DOWNLOAD_DIR,
            "%(playlist_title).80s",
            "%(playlist_index)03d - %(title).100s [%(id)s].%(ext)s"
        ),

        # Only the chosen range, e.g. "5-12"
        "playlist_items": f"{start}-{end}",
        "noplaylist": False,

        # Skip private/removed videos instead of stopping the whole playlist.
        "ignoreerrors": True,

        "quiet": True,
        "progress_hooks": [make_playlist_hook(start, selected)],
        **RELIABILITY_OPTIONS,
    }


def download_playlist_from_url(url):
    """Download a full YouTube playlist, or only a range of it."""
    url = url.strip()

    if not is_valid_url(url):
        print("Please paste a valid link starting with http:// or https://")
        return

    print("\nFetching playlist details...")

    try:
        info = fetch_playlist_info(url)
    except Exception as e:
        print("Playlist error:", e)
        return

    if info.get("_type") != "playlist":
        print("This is not a playlist link. Use option 2 for a single video.")
        return

    entries = list(info.get("entries") or [])

    if not entries:
        print("This playlist is empty or not accessible (it may be private).")
        return

    playlist_title = info.get("title") or "Playlist"

    print(f"\nPlaylist : {playlist_title}")
    print(f"Channel  : {info.get('uploader') or info.get('channel') or 'Unknown'}")
    print(f"Videos   : {len(entries)}")

    chosen_range = ask_range(entries)
    if not chosen_range:
        return
    start, end = chosen_range

    chosen_format = ask_format()
    if not chosen_format:
        return
    quality_label, format_options = chosen_format

    # Step 3: confirm and start
    selected = end - start + 1

    print(f"\nPlaylist : {playlist_title}")
    print(f"Range    : {start} to {end} ({selected} video{'s' if selected != 1 else ''})")
    print(f"Format   : {quality_label}")
    print(f"Saving to: {DOWNLOAD_DIR}/ (inside a folder named after the playlist)")

    if input("\nStart download? (y/n): ").strip().lower() != "y":
        print("Cancelled.")
        return

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    options = build_options(format_options, start, end)

    try:
        print("\nDownloading playlist... (Ctrl+C to pause)")

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        print("\n\nPlaylist download finished!")
        print(f"Saved in '{DOWNLOAD_DIR}', inside a folder named after the playlist.")
        print("If any video was private or removed, it was skipped (see messages above).")

    except KeyboardInterrupt:
        print(
            "\n\nDownload paused. Run it again with the same link "
            "and range to resume."
        )

    except Exception as e:
        print("Download error:", e)
