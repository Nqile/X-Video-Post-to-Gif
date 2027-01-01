# X Video Post to GIF

Turns a screen recording of a video post on X (Twitter) into a clean, looping GIF. It finds the video inside the recording, crops out X's buttons and black background, and keeps the file under a size limit.

![A woman in a beanie reacts to something off camera during a livestream](docs/demo.gif)

Made with the same steps as this project, from a 15-second screen recording. X's controls, the black borders and the rounded corners are gone. The livestream bar and comments are part of the original video, so they stay. The clip shows Tokyo Toni and belongs to its original creator.

## Why I made it

I save a lot of reaction clips from X. Each one meant recording the screen, cropping out the buttons, trimming, and then shrinking the file until it would upload.

I wanted something simpler: give it a recording, get a GIF back.

## Who did what

| | |
| --- | --- |
| **Elian** (me) | Spotted the problem, set the rules (remove X's interface, compress instead of cropping into the picture, stay under 50 MB), and tried the process on real clips |
| **Claude** | Wrote the code and tested it |

I don't claim to have written the code. This project shows how I use AI to build a tool: decide what's needed, set the limits, and check the result.

## How it works

```mermaid
flowchart TD
  A[Screen recording] --> B[Find the video]
  B --> C[Crop the border and controls]
  C --> D[Make the GIF]
  D -->|too big| E[Lower the quality a little]
  E --> D
  D -->|fits| F[Finished GIF]
```

1. **Find the video.** It checks how bright each spot gets over the whole recording. The video is the biggest block that lights up. Thin buttons and text on black don't fill enough space to count.
2. **Crop.** It cuts to that block, then trims 6 more pixels from each side to remove the rounded corners.
3. **Make the GIF.** It builds a color palette for that clip, so the colors stay close to the original.
4. **Check the size.** If the file is too big, it lowers the frame rate, then the number of colors. It only shrinks the picture as a last resort, and never crops into it to save space.

There's no AI in the tool itself, so it's free to run and nothing leaves your computer.

## How to use it

### Set it up once

1. Install [Python](https://www.python.org/downloads/) 3.9 or newer and [FFmpeg](https://ffmpeg.org/download.html).
2. Download this repository and open a terminal in its folder.
3. Run `pip install -r requirements.txt`.

### Make a GIF

1. Record the post with any screen recorder. On Windows 11, press **Win + Shift + R**. Move your mouse off the video so the controls fade.
2. Run:

```
python make_gif.py recording.mp4
```

The GIF is saved next to the recording, with the same name.

### Options

| Option | What it does |
| --- | --- |
| `-o name.gif` | Chooses the GIF's name |
| `--start 2 --end 7` | Keeps only that part, in seconds |
| `--max-mb 10` | Sets the size limit. It's 50 MB if you leave it out |
| `--small` | Makes the longest side 400 pixels, for chat apps |
| `--crop 400:300:60:70` | Sets the crop yourself: width, height, left, top. `none` turns cropping off |
| `--inset 10` | Trims more from each side, if a corner is still showing |

If you use Claude, give it this repository and a recording, and it can do all of this for you. Its instructions are in [CLAUDE.md](CLAUDE.md).

## Good to know

- **It needs a recording.** The tool doesn't download anything from X.
- **Giving Claude an X link may not work.** Claude's workspace blocks X by default. Allowing it means adding X's domains in Claude's settings, which needs a paid Claude plan. Even then, X can refuse some posts, like ones that need a login. A recording avoids all of this.
- **Use X's dark mode.** The crop looks for a dark background. In light mode, set `--crop` yourself.
- **Buttons on top of the video stay.** Only what's outside the picture can be cropped without losing part of it.
- **Very dark videos can be cropped too tightly.** Check the result, and use `--crop` if something is missing.
- **Smaller files look rougher.** In one test, a heavy 10-second clip went from 111 MB to 44 MB. The picture stayed the same size, but the motion was choppier.
- **GIFs have no sound.**
- **Be careful with other people's clips.** Check that you're allowed to use them, and give credit.

## Needs fixing

- **The demo GIF isn't on Tenor yet.** Tenor's Google sign-in wasn't working on January 1, 2027. Once it's back, upload `docs/demo.gif` with the tags "stan twitter", "flop twitter" and "twitter crop", and link it here.

## Not built yet

- Removing a repeated intro when the recording catches the video looping. For now, trim it with `--start` and `--end`.

## Files

| Path | What it is |
| --- | --- |
| `make_gif.py` | The whole tool |
| `requirements.txt` | The one Python package it needs |
| `docs/` | The GIFs for this page and my portfolio |
| `CLAUDE.md` | Instructions for Claude |
