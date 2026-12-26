# Steps for an AI assistant

Someone has asked you to make them a halfshell wallpaper. They may not code, so do the work yourself, and say what's happening briefly, in everyday words, without talking down to them. Ask one question at a time. The commands below run from this folder.

You need to be able to run commands on their own computer. If you're in an ordinary chat or a cloud session, stop and tell them to use an app that can: the Code tab in the Claude desktop app, with Local chosen; Codex in the ChatGPT desktop app; or Google's Antigravity, for Gemini.

The finished 4K wallpaper can also be downloaded from https://github.com/montybwolfe/halfshell/releases, as videos and a still. Tell them that first, and that making the 4K video themselves takes many hours even on a strong graphics card, and much longer on a Mac or without a graphics card. If they'd be happy with it, download the one that suits their computer (`README.md` says which) and go to step 5. Those videos show as 24 hours long, because the 20-second loop is repeated inside them. The ones you make here are 20 seconds long. With the settings as they are, that's also what they'd end up making, so the reason to carry on is to have their own version. Ask whether they'd like a new arrangement of the balls, other colours, or both.

Everything goes in this folder. Don't use administrator rights, change system settings, or edit halfshell's code to get past a problem.

## 1. Look before you install

Find out these things without asking:

- **The computer:** this needs Windows 10 or 11 on an Intel or AMD processor, a Mac with an M-series chip, or Linux on an Intel or AMD processor. On anything else, stop and explain that it won't work there.
- **The graphics card:** NVIDIA, AMD, and Intel cards and Apple's own chips can all speed it up. Without one that Blender can use, it still works, but slowly.
- **Free space:** setting up takes 2 to 3 GB. Step 4 tells you what a moving wallpaper needs.
- **This folder:** if it's inside OneDrive, iCloud Drive, Dropbox, or Google Drive, move it to a new folder in their home folder. On a Mac or Windows, Desktop and Documents are often synced too.

## 2. Set it up

Tell them that you'd like to download about 0.5 GB: Python, Blender (the 3D program that draws the picture), and a few smaller parts. It all goes in a folder called `.venv` inside this one, and deleting this folder removes it. Nothing that's already on their computer changes. **Wait for their yes.**

| | |
|---|---|
| Windows | `powershell -ExecutionPolicy Bypass -File setup.ps1` |
| Mac or Linux | `sh setup.sh` |

This needs the internet, so if your commands are kept offline, ask them to allow it. It can take several minutes on a slow connection, so run it in the background. If it's interrupted, run it again.

From here on, PYTHON means `.venv\python\Scripts\python.exe` on Windows and `.venv/python/bin/python` on a Mac or Linux. Now check that everything works:

```
PYTHON halfshell.py check holmium
```

Each line starts with `ok`, `note`, or `PROBLEM`. The line under a problem says how to fix it. Ask before you install anything else, such as a graphics driver, then run the check again.

## 3. Make a quick picture

First make the changes they asked for, in `atoms/holmium.toml`:

- **A new arrangement:** change `seed` to any other whole number, then run `PYTHON halfshell.py place holmium`. It takes about a minute. The atom keeps its shape, and the balls are scattered afresh.
- **Other colours:** the pink is `dark`, `mid`, and `pale` under `[featured]`, which need changing together, and the silver is `ramp` under `[others]`. They're linear Display P3, not the usual 0 to 255. These don't need `place`.

After that, `check` will say that its test picture is different from the saved one. That's expected.

Then draw it:

```
PYTHON halfshell.py frame holmium --at 10
```

This makes `out/holmium/preview.png`, a small and slightly rough one. Look at it yourself, beside `images/holmium.png`. It should be the same atom: silver outside, a wedge cut away, pink inside, and a white light in the middle, on black. Only what they asked you to change should differ. Then open it on their screen.

Ask which they'd like:

- **A still wallpaper.** One sharp 4K picture.
- **A moving wallpaper.** A 20-second video that repeats. It takes far longer to make, often many hours, and you'll time it before they decide.

## 4. Make the wallpaper

### Still

```
PYTHON halfshell.py frame holmium --preset high --at 10
```

It makes `out/holmium/high.png`, 10 seconds into the loop, which is the moment in `images/holmium.png` and in the still on the releases page. Tell them it takes a few minutes with a good graphics card, and much longer without one. Then run it in the background. It doesn't say how far along it is.

### Moving

Find out how big their screen is, and suggest the preset that suits it:

| Preset | Size | Frames |
|---|---|---|
| `preview` | 1280 × 720 | 600 |
| `low` | 1920 × 1080 | 600 |
| `medium` | 2560 × 1440 | 1,200 |
| `high` | 3840 × 2160 | 1,200 |

If `check` said that it will render on the processor, start with `preview` whatever the screen. Then time a few real frames, in the background. This usually stops within about 15 minutes:

```
PYTHON halfshell.py time holmium --preset low
```

Tell them how many hours the whole thing will take and how much space it needs, exactly as measured, and when it would finish if it started now. If that's too long, offer a smaller preset and time that one. Don't guess a time from a different preset. **Wait for their yes before you start.**

```
PYTHON halfshell.py loop holmium --preset low
```

Run it in the background, and tell them:

- The computer needs to stay on and plugged in, with a laptop's lid open, and the app you're running in needs to stay open. On Linux, sleep has to be turned off as well.
- They can use the computer meanwhile, though it may feel slow.
- They can stop whenever they like. If it stops for any reason, the same command carries on from the last finished frame. They only need to come back to this chat and say "carry on".

The output says how long is left. It finishes with `out/holmium/holmium_low.mp4`. Open the video, and check that it plays and that the end runs into the beginning.

## 5. Put it on their desktop

Copy the finished picture or video to their Pictures or Videos folder first, and use that copy. The picture is 16:9 on pure black, so on a screen of another shape, choose "fit" and a black background.

**A still** needs nothing extra. Offer to set it for them.

**A moving wallpaper** needs a small app on most computers. Explain that, and ask before you install one:

- **Windows:** [Lively Wallpaper](https://github.com/rocksdanister/lively) is free, and they drag the video into its window. Get it from the Microsoft Store or from that page, because there are copies with similar names. If they already have Wallpaper Engine from Steam, that plays the video too.
- **Mac:** [Phosphene](https://github.com/kageroumado/phosphene) is free and needs macOS 26 or later. They choose the video in Phosphene, then choose Phosphene in System Settings, under Wallpaper. For better colour, make another video from the same frames with `PYTHON halfshell.py video holmium --preset low --format sdr`.
- **Linux:** it depends on their desktop, so look up what works with it.

## 6. Finish

Tell them where the finished file is. If they made a video, the frames in `out/holmium/` can take up a lot of space. Say how much, and offer to delete them. Explain that making another video would then mean rendering everything again, and delete them only if they say yes.

If something went wrong that you couldn't fix, tell them plainly what happened, and that they can report it at https://github.com/montybwolfe/halfshell/issues.
