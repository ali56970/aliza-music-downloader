# Aliza Music Downloader (starter project)

## What this first build includes
- Dark/light theme toggle
- Multiple URLs (one per line), processed one by one
- Playlist URL support through yt-dlp
- MP3 extraction at 128/192/320 kbps
- Custom save folder (defaults to F:\Music if F: exists)
- Activity log and cancel button

## Requirements on the target PC
- Windows 10/11
- yt-dlp installed and available in PATH
- FFmpeg installed and available in PATH
- Deno recommended for current YouTube extraction support

This installer packages the GUI only. It intentionally uses your existing yt-dlp and FFmpeg installations.

## Build the installer with GitHub Actions
1. Create a GitHub repository named `aliza-music-downloader`.
2. Upload all files/folders from this project to the repository root.
3. Open the repository's Actions tab.
4. Select `Build Windows Installer` and click `Run workflow`.
5. When the workflow completes, open its run page and download the `Aliza-Music-Downloader-Installer` artifact.
6. Extract the artifact ZIP; run `AlizaMusicDownloaderSetup.exe`.

## Notes
- The app downloads only content you own or are authorized to download.
- The first version processes URLs sequentially. Pause/resume and download history are not included yet.
- If yt-dlp or FFmpeg is not found, install them and restart the app.
