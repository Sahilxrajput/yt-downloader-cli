"""Settings shared across the whole project."""

DOWNLOAD_DIR = "downloads"

# Video quality choices: menu key -> (label, max height in pixels)
VIDEO_QUALITIES = {
    "1": ("360p", 360),
    "2": ("480p", 480),
    "3": ("720p (recommended for long videos)", 720),
    "4": ("1080p", 1080),
    "5": ("Best available", None),
}

# Convert downloaded audio to MP3
MP3_POSTPROCESSORS = [{
    "key": "FFmpegExtractAudio",
    "preferredcodec": "mp3",
    "preferredquality": "192",
}]

# Long-download safety: resume partial files, retry on network errors,
# and download fragments in parallel for better speed.
RELIABILITY_OPTIONS = {
    "continuedl": True,
    "retries": 10,
    "fragment_retries": 10,
    "concurrent_fragment_downloads": 4,

    # If ffmpeg is not on your PATH, uncomment and set its folder:
    # "ffmpeg_location": r"C:\ffmpeg\bin",
}
