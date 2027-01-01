# Making a GIF

The person gives a screen recording of a video post on X. Give back one clean, looping GIF.

1. **Look first.** Make a contact sheet: `ffmpeg -i clip.mp4 -vf "fps=1,scale=320:-2,tile=5x6" -frames:v 1 sheet.png`. Note where the controls are, and any false start or repeat.
2. **Run** `python make_gif.py clip.mp4 -o short-name.gif`, with `--start` and `--end` if it needs a trim. Name the file after what happens in it, not who is in it.
3. **Check the result.** View frames on a bright border, so leftover black edges show: `ffmpeg -i short-name.gif -vf "fps=2,pad=iw+12:ih+12:6:6:magenta,tile=5x4" -frames:v 1 check.png`. Include the first and last frames.
4. **Fix** leftover corners with `--inset`, and a wrong crop with `--crop`.

If you only get a link
- X is blocked in Claude's workspace unless the person has a paid plan and has allowed X's domains in their settings. A chat that was already open may not pick up the change.
- If it's blocked, say so and ask for a screen recording. Don't look for a way around the block.

Rules
- Keep the full length unless the person asks for a trim. Removing a repeated intro is fine.
- To make a file smaller, compress it. Don't crop into the picture or cut time.
- Leave in anything that's part of the original video, like captions or a livestream bar. Mention it.
- If a control covers the picture and cropping it would cut the subject, keep the picture and say what's still showing.
- Don't commit recordings or other people's clips to this repository. The only GIFs here are the demos in `docs/`.
