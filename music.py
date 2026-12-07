"""Song search, lyrics and streaming."""

import vlc
import yt_dlp

from ytmusicapi import YTMusic

yt = YTMusic()


def search_song(query):
    results = yt.search(query, filter="songs", limit=5)

    if not results:
        print("No songs found.")
        return None

    for i, song in enumerate(results):
        artists = ", ".join(
            artist["name"] for artist in song.get("artists", [])
        )

        print(
            f"{i + 1}. {song['title']} - {artists}"
            f" ({song.get('duration', 'Unknown')})"
        )

    try:
        choice = int(input("\nSelect song: ")) - 1

        if choice < 0 or choice >= len(results):
            print("Invalid selection.")
            return None

        return results[choice]

    except ValueError:
        print("Please enter a valid number.")
        return None


def get_lyrics(video_id):
    try:
        watch_data = yt.get_watch_playlist(video_id)
        lyrics_browse_id = watch_data.get("lyrics")

        if not lyrics_browse_id:
            print("Lyrics are not available for this song.")
            return

        lyrics_data = yt.get_lyrics(lyrics_browse_id)

        if not lyrics_data:
            print("No lyrics found.")
            return

        print("\n--- LYRICS ---\n")
        print(lyrics_data["lyrics"])
        print("\nSource:", lyrics_data.get("source", "Unknown"))

    except Exception as e:
        print("Lyrics error:", e)


def stream_song(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"

    options = {
        "format": "bestaudio/best",
        "quiet": True,
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False)

            print("\nPlaying:", info.get("title"))

            stream_url = info["url"]

            player = vlc.MediaPlayer(stream_url)
            player.play()

            input("\nPress Enter to stop playback...")
            player.stop()

    except Exception as e:
        print("Streaming error:", e)
