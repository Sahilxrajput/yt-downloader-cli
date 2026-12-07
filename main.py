"""Entry point: run with  python main.py"""

from menus import link_menu, playlist_menu, song_menu


def main():
    print("1. Search a song (lyrics / stream / download)")
    print("2. Download a video from a YouTube link")
    print("3. Download a YouTube playlist (full or range)")

    choice = input("\nChoose option: ").strip()

    if choice == "1":
        song_menu()

    elif choice == "2":
        link_menu()

    elif choice == "3":
        playlist_menu()

    else:
        print("Invalid option.")


if __name__ == "__main__":
    main()
