"""Interactive menus that connect the user's choices to the features."""

from downloader import download_song, download_video, download_video_from_url
from music import get_lyrics, search_song, stream_song
from playlist import download_playlist_from_url


def song_menu():
    query = input("Enter song name or artist: ")

    song = search_song(query)

    if not song:
        return

    video_id = song["videoId"]

    print("\n1. Get Lyrics")
    print("2. Stream Music")
    print("3. Both")
    print("4. Download Audio")
    print("5. Download Video")

    choice = input("\nChoose option: ")

    if choice == "1":
        get_lyrics(video_id)

    elif choice == "2":
        stream_song(video_id)

    elif choice == "3":
        get_lyrics(video_id)
        stream_song(video_id)

    elif choice == "4":
        download_song(video_id)

    elif choice == "5":
        download_video(video_id)

    else:
        print("Invalid option.")


def link_menu():
    url = input("\nPaste YouTube video link: ")
    download_video_from_url(url)


def playlist_menu():
    url = input("\nPaste YouTube playlist link: ")
    download_playlist_from_url(url)
