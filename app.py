"""Spike Clipper: counts Twitch chat every 10 seconds and, when it spikes, saves the
20 seconds of stream before the spike as a clip.

    python app.py                      open the dashboard
    python app.py xqc                  start watching a live channel right away
    python app.py chat.json            find clips in a past broadcast (TwitchDownloader chat export)
"""

from __future__ import annotations

import argparse
import sys
import tempfile
import webbrowser
from pathlib import Path

from spike_clipper import media
from spike_clipper.detector import SENSITIVITY
from spike_clipper.jobs import Settings
from spike_clipper.recorder import clean_stale_buffers
from spike_clipper.server import ClipperApp, start_server

HERE = Path(__file__).resolve().parent


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except AttributeError:
            pass

    p = argparse.ArgumentParser(description="Auto-clip Twitch streams when chat spikes.")
    p.add_argument("target", nargs="?", help="live channel (e.g. xqc) or a chat export file (.json) of a past broadcast")
    p.add_argument("--video", default="", help="VOD link or video file for a chat export (default: the VOD named in the chat file)")
    p.add_argument("--before", type=float, default=20, help="seconds kept before the spike (default 20)")
    p.add_argument("--after", type=float, default=5, help="seconds kept after the spike (default 5)")
    p.add_argument("--interval", type=float, default=10, help="how often chat is counted, in seconds (default 10)")
    p.add_argument("--sensitivity", choices=list(SENSITIVITY), default="medium")
    p.add_argument("--quality", default="best", help="stream quality, e.g. best, 1080p60, 720p60 (default best)")
    p.add_argument("--max-clips", type=int, default=10, help="past broadcasts: keep the N biggest spikes (default 10)")
    p.add_argument("--precise", action="store_true", help="re-encode for frame-exact cuts (slower)")
    p.add_argument("--vertical", choices=["blur", "crop", "facecam", "off"], default="blur",
                   help="9:16 version of each clip for channels without a saved layout (default blur)")
    p.add_argument("--subtitles", choices=["white", "mint", "yellow", "off"], default="mint",
                   help="subtitles on the 9:16 versions, for channels without a saved choice (default mint)")
    p.add_argument("--clips-dir", default=str(HERE / "clips"), help="where clips are saved")
    p.add_argument("--port", type=int, default=8787)
    p.add_argument("--no-browser", action="store_true", help="don't open the dashboard automatically")
    args = p.parse_args(argv)

    defaults = Settings().merged({
        "before": args.before, "after": args.after, "interval": args.interval, "sensitivity": args.sensitivity,
        "quality": args.quality, "max_clips": args.max_clips, "precise": args.precise,
    })
    clips_root = Path(args.clips_dir).resolve()
    clips_root.mkdir(parents=True, exist_ok=True)
    # The rolling video buffer lives in the temp folder (lots of small files; keep them out of OneDrive).
    buffer_root = Path(tempfile.gettempdir()) / "spike-clipper"
    clean_stale_buffers(buffer_root)
    app = ClipperApp(clips_root, buffer_root, defaults, vertical_default=args.vertical, subtitles_default=args.subtitles)
    server, port = start_server(app, args.port)
    url = f"http://127.0.0.1:{port}/"

    print(f"Spike Clipper is running: {url}")
    print(f"Clips are saved to: {clips_root}")
    tools = media.check_tools()
    if not tools["ffmpeg"]:
        print("WARNING: ffmpeg not found. Install it with:  winget install Gyan.FFmpeg")
    if not tools["streamlink"]:
        print("WARNING: streamlink not installed. Run:  pip install -r requirements.txt")
    print("Press Ctrl+C to quit.\n")

    if args.target:
        target = Path(args.target.strip('"'))
        try:
            if target.suffix.lower() in (".json", ".gz", ".txt") and target.is_file():
                job = app.start_vod(target.read_bytes(), target.name, args.video, {})
            else:
                job = app.start_live(args.target, {})
            print(f"Started: {job.name}")
        except (ValueError, OSError) as exc:
            print(f"Couldn't start {args.target}: {exc}")

    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        app.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
