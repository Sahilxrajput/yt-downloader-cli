# YouTube Music & Video Downloader

Search songs, read lyrics, stream music, and download songs (mp3),
videos (mp4) and whole playlists (or a range of one) from YouTube.

## Setup

Use a virtual environment (venv) so this project's packages stay separate
from the rest of your system. Run these inside the `yt_downloader` folder.

Windows:

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt

Linux / macOS:

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

You also need **ffmpeg** (merging video + audio, mp3 conversion) and
**VLC** (streaming) installed on your computer. They are normal programs,
not Python packages, so you install them once, outside the venv.

If you push this project to GitHub, add `venv/` to a `.gitignore` file
so the environment is not uploaded.

## Run

Activate the venv first (see Setup), then:

    python main.py

## Updating yt-dlp

YouTube changes often. If downloads suddenly stop working, update yt-dlp
inside the venv:

    pip install -U yt-dlp

## Project structure

    main.py        entry point and main menu
    menus.py       song / link / playlist menus
    music.py       song search, lyrics, streaming
    downloader.py  single song (mp3) and single video (mp4) downloads
    playlist.py    full-playlist and range downloads
    utils.py       formatting, progress bar, input prompts
    config.py      download folder, quality list, shared yt-dlp options

Downloads are saved in the `downloads/` folder
(playlists go into `downloads/<playlist name>/`).