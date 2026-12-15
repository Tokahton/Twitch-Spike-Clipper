# Spike Clipper

**Clips the moment Twitch chat goes off.**
Donations btc wallet: bc1qdm2ey7q8l3t0207p9gq5m4vlk7f8rnmfg0thkm

Spike Clipper counts Twitch chat every 10 seconds. When chat suddenly jumps well above its
normal level, something just happened on stream, so it saves the 20 seconds before the spike
(plus 5 seconds after, for the reaction) as an MP4 clip. Every clip also gets a vertical 9:16
version with subtitles for TikTok, Shorts and Reels, and a score out of 100 so you know which
ones are worth posting.

Everything runs on your own PC, in a local web dashboard. No Twitch login, no paid AI service.

<img width="1400" height="1000" alt="image" src="https://github.com/user-attachments/assets/a9b6cac6-35e1-475b-a87e-553c2e785e6c" /><img width="1400" height="1000" alt="image" src="https://github.com/user-attachments/assets/efaf5197-ca9c-4308-8644-b5985868950c" /><img width="1400" height="1000" alt="image" src="https://github.com/user-attachments/assets/2f148302-c546-4a44-b666-ee4c0a38d6e3" />



*Screenshots use made-up demo data and test-pattern video.*

> Only clip and post streamers who allow it. Many have a `!clipping` command that explains their rules.

## What it does

- **Live channels**: type a channel name and it keeps the last few minutes of the stream on
  disk, cutting a clip from that buffer whenever chat spikes. There's also a **Clip now**
  button. Start it before the streamer goes live: it checks every 30 seconds and starts
  recording by itself, and waits for the next stream after one ends.
- **Past broadcasts**: give it the chat of an old stream (exported with
  [TwitchDownloader](https://github.com/lay295/TwitchDownloader)). It finds the biggest
  spikes and cuts them straight from the VOD, downloading only those parts.
- **Vertical 9:16 versions** (1080×1920) with three layouts: blurred background, center
  crop, or **facecam + gameplay**, where the streamer's webcam is found automatically in
  every clip and follows them when they move it.
- **Subtitles** of what's said, a few words at a time in big outlined text, placed so they
  never cover the gameplay.
- **A clip score** out of 100, from the chat spike, how many people reacted, how loud the
  moment got, how much was said, and whether the streamer was on camera.
- **Titles and hashtags** written for each clip.
- **Posting** to YouTube, Instagram, X, Threads, Bluesky and more through your own
  [Upload-Post](https://upload-post.com) account (now, scheduled, or automatically for the
  best clips), and to **TikTok through Brave**, for free.

## Setup (Windows)

You need [Python](https://www.python.org/downloads/) 3.10 or newer and ffmpeg:

```
winget install Gyan.FFmpeg
```

Then double-click **start.bat**. The first run creates a `.venv` and installs
[`requirements.txt`](requirements.txt). The dashboard opens at http://127.0.0.1:8787.

Or by hand, on any system:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

It's made and tested on Windows. The core should run on macOS and Linux too, but TikTok
posting through Brave looks for Brave in its usual Windows folders.

### Subtitles (optional)

Subtitles use [faster-whisper](https://github.com/SYSTRAN/faster-whisper), whose packages
can lag behind new Python releases, so they run in a separate Python. Set it up once in this
folder, with a Python faster-whisper supports (3.10 to 3.14 at the time of writing):

```
py -3.12 -m venv .speech-venv
.speech-venv\Scripts\python -m pip install -r requirements-speech.txt
```

The Whisper `small` model (about 490 MB) downloads on first use. Without this, clips are
made without subtitles and the activity log says why. To use a different Python that has
faster-whisper, set `SPIKE_CLIPPER_SPEECH_PYTHON` to its `python.exe`.

## Using it

Clips are saved in the `clips` folder, one subfolder per channel, named by time and chat's
most-spammed word: `clips/somechannel/2026-11-18_21-04-33_KEKW.mp4`. The 9:16 versions go
in `clips/<channel>/vertical/`.

From a terminal (or drag a chat `.json` file onto `start.bat`):

```
start.bat somechannel                                 watch a live channel
start.bat chat.json                                   clip a past broadcast from its chat export
start.bat chat.json --video "D:\vods\stream.mp4"      use a VOD you already downloaded
```

Options: `--before 20 --after 5 --interval 10 --sensitivity low|medium|high --quality 720p60
--max-clips 10 --precise --vertical blur|crop|facecam|off --subtitles mint|white|yellow|off
--clips-dir D:\clips --port 8787 --no-browser`.

## How a spike is decided

1. Chat is counted in 10-second buckets. Each chatter counts at most twice per bucket, and
   bots (Nightbot, StreamElements, …) are ignored, so one spammer can't fake a spike.
2. "Normal" is the median of the last 5 minutes. A bucket is a spike when it's at least
   **2× normal** and also far outside the usual wobble (Medium sensitivity; Low = 2.5×,
   High = 1.6×). Quiet chats need at least 8 messages.
3. Chat is only judged while the stream is live and being recorded, and the first minute
   of each stream is spent learning its normal level, so the rush of hellos at the start
   isn't a spike. After a spike, chat has to calm down before the next one can fire. Raids
   are ignored for 60 seconds.
4. Inside the spike bucket it finds the second chat actually took off, and the clip covers
   20 s before that and 5 s after.

## Clip score

![A clip's score: 94 out of 100, with a bar for each part](docs/screenshots/clip-score.png)

Every clip gets a score out of 100: **Great** 80+, **Good** 65+, **OK** 45+, else **Weak**.
Click the badge for the breakdown, and sort clips by **best score first**. It's worked out on
your PC from what Spike Clipper measures itself, with no AI service or key. Inspired by
[OpenShorts](https://github.com/mutonby/openshorts)' virality score.

| Part | What it measures | Points |
|---|---|---|
| Chat spike | How far chat jumped above normal (8× or more: full) | 30 |
| Chatters | How many different people reacted (150 or more: full) | 10 |
| Chat's reaction | How much of chat was laughing, hyped or shocked, and how many typed the same thing | 10 |
| Loud moment | How much louder the moment was than the rest of the clip (+12 LU: full) | 25 |
| Talking | Words said per second, and excited lines (needs subtitles set up) | 15 |
| Streamer on camera | Their face was found in the clip | 10 |

A part that can't be measured is left out, and the score is out of the parts that are left.

## Vertical versions and the facecam

Pick a 9:16 layout per channel:

- **Blurred background** (default): the whole frame across the middle, with a blurred copy
  filling the rest. Works for any stream.
- **Center crop**: the middle of the frame fills the screen.
- **Facecam + gameplay**: the streamer's camera on top, gameplay below.

To find the facecam it reads one frame every 2 seconds of the clip, finds faces with
[YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet)
(OpenCV's small face detector, MIT licence, included in `spike_clipper/models/`), keeps the
face that stays put while the game around it changes, and looks for the webcam's rectangle
around it. Faces in the game, posters and HUD portraits are skipped. With no face (camera
off, a VTuber) it uses where the facecam was last found, if it's still there, or the blurred
background. **Facecam: auto…** shows what it finds, and lets you draw your own box instead.

Rendering uses your graphics card's video encoder when there is one (NVIDIA, AMD or Intel).

## Posting

![The Posting window: Upload-Post API key, TikTok through Brave, and the list of posts](docs/screenshots/posting.png)

### Upload-Post

[Upload-Post](https://upload-post.com)'s free plan gives 10 uploads a month (each platform a
clip goes to counts as one) to YouTube, Instagram, X, Threads, Bluesky and more. TikTok needs
their paid plan, or use TikTok through Brave below.

1. Sign up, create a profile under **Manage Users**, connect your accounts to it, and copy an
   API key from **API Keys**.
2. In the dashboard, click **Posting…**, paste the key, and pick the profile and platforms.

Then **Post…** on a clip posts its 9:16 version now or at a time you pick, **Schedule the
best clips** spreads your best unposted clips over the coming days, and **Auto-post** (off
by default) posts high-scoring chat-spike clips by themselves, a few a day at most.

Your key is saved in `clips/posting.json` on your PC and only ever sent to
api.upload-post.com. The dashboard only shows its last 4 characters.

### TikTok through Brave (free)

Posts to TikTok the way you would by hand, by driving [Brave](https://brave.com) with
[Playwright](https://playwright.dev/python/): TikTok Studio's upload page, the video, the
caption, Post.

1. In **Posting…**, type your TikTok username.
2. Click **Sign in to TikTok…**. A Brave window opens with a profile of Spike Clipper's own
   (the `tiktok-profile` folder, separate from your everyday Brave). Sign in there yourself and
   close it. Spike Clipper never sees or stores your password.
3. Click **Check** to confirm it's signed in to that account.

Before each post it checks it's signed in to your account. If TikTok shows a puzzle or asks
you to verify, it waits up to 5 minutes for you to solve it; it never tries to get past those
checks. It posts right away (no scheduling), and the TikTok Brave window must be closed while
it posts.

> Automated posting goes against how TikTok wants accounts used and can get an account
> limited, so keep it to a few posts a day. When TikTok changes its website, posting may fail
> with "Timed out waiting for ..." until `spike_clipper/tiktok.py` is updated.

## Tips

- **Clips start a bit early or late?** Chat reacts a few seconds after the moment. Raise
  `after` if clips end too soon, or `before` if the setup gets cut off.
- **Too many or too few clips?** Change Sensitivity. Small chats spike less cleanly; High
  works better there.
- **Exact cuts** re-encodes each clip so it starts on the exact frame. Off (default) is
  instant and lossless but starts on the nearest keyframe (about 2 s on Twitch).
- **Ads**: streamlink skips Twitch ads, so a spike during an ad break has no video for those
  seconds.

## Files

| File | What it does |
|---|---|
| `app.py` | Starts the dashboard (and optionally a job) |
| `start.bat` | Sets up `.venv` on first run, then starts `app.py` |
| `requirements.txt` | Python packages (streamlink, numpy, OpenCV, Playwright) |
| `requirements-speech.txt` | The speech add-on for subtitles (faster-whisper) |
| `spike_clipper/detector.py` | Chat counting and spike detection |
| `spike_clipper/chat.py` | Reads live chat (anonymous, read-only) and chat export files |
| `spike_clipper/recorder.py` | Rolling buffer of the live stream (streamlink → ffmpeg) |
| `spike_clipper/media.py` | ffmpeg cutting, encoder choice, VOD lookup |
| `spike_clipper/vertical.py` | 9:16 layouts and the background renderer |
| `spike_clipper/facecam.py` | Finds the streamer's webcam in a clip |
| `spike_clipper/subtitles.py` | Subtitles: grouping words into captions, the caption file |
| `spike_clipper/speech_worker.py` | Speech to text, run in the `.speech-venv` |
| `spike_clipper/scoring.py` | The clip score |
| `spike_clipper/titles.py` | Titles, captions and hashtags |
| `spike_clipper/posting.py` | Posting through Upload-Post: uploads, schedules, auto-posting |
| `spike_clipper/tiktok.py` | Posting to TikTok through Brave |
| `spike_clipper/jobs.py` | Live and past-broadcast jobs, the clip queue |
| `spike_clipper/server.py` | Local web server and API for the dashboard |
| `spike_clipper/web/index.html` | The dashboard |
| `tests/` | Run with `python -m unittest` |

Your clips, settings, API key and TikTok sign-in stay in `clips/` and `tiktok-profile/`,
which `.gitignore` keeps out of git.

## License

[MIT](LICENSE). The YuNet face detection model in `spike_clipper/models/` has its own MIT
licence, next to it.
