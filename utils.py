"""Small helpers: formatting, progress display and user prompts."""

from config import VIDEO_QUALITIES


def format_duration(seconds):
    if not seconds:
        return "Unknown"

    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_size(num_bytes):
    if not num_bytes:
        return "Unknown"

    gb = num_bytes / (1024 ** 3)
    if gb >= 1:
        return f"{gb:.2f} GB"
    return f"{num_bytes / (1024 ** 2):.0f} MB"


def is_valid_url(url):
    return url.startswith(("http://", "https://"))


def progress_hook(d):
    if d["status"] == "downloading":
        downloaded = d.get("downloaded_bytes") or 0
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        speed = d.get("speed")
        eta = d.get("eta")

        percent = f"{downloaded / total * 100:5.1f}%" if total else "  ...  "
        speed_text = f"{speed / (1024 ** 2):.1f} MB/s" if speed else "-- MB/s"
        eta_text = format_duration(eta) if eta else "--:--"

        print(
            f"\r  {percent} of {format_size(total)}"
            f" | {speed_text} | ETA {eta_text}   ",
            end="",
            flush=True,
        )

    elif d["status"] == "finished":
        print("\n  Stream downloaded.")


def ask_number(prompt, low, high, default):
    """Keep asking until the user enters a number in [low, high]."""
    while True:
        raw = input(f"{prompt} ({low}-{high}, default {default}): ").strip()

        if not raw:
            return default

        if raw.isdigit() and low <= int(raw) <= high:
            return int(raw)

        print(f"Please enter a number between {low} and {high}.")


def ask_video_quality():
    print("\nSelect video quality:")

    for key, (label, _) in VIDEO_QUALITIES.items():
        print(f"{key}. {label}")

    choice = input("\nQuality (default 3): ").strip() or "3"

    if choice not in VIDEO_QUALITIES:
        print("Invalid choice, using 720p.")
        choice = "3"

    return VIDEO_QUALITIES[choice]


def build_format(max_height):
    # Prefer mp4/m4a streams (no re-encoding, plays everywhere),
    # then fall back to any video + audio, then to a single combined file.
    height = f"[height<={max_height}]" if max_height else ""

    return (
        f"bestvideo{height}[ext=mp4]+bestaudio[ext=m4a]/"
        f"bestvideo{height}+bestaudio/"
        f"best{height}"
    )


def estimate_size(info):
    formats = info.get("requested_formats") or [info]
    total = 0

    for fmt in formats:
        total += fmt.get("filesize") or fmt.get("filesize_approx") or 0

    return total or None
