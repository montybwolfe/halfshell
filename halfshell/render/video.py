"""Makes the videos from finished frames, with ffmpeg."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

from halfshell.render.finish import display_p3, small_frame, video_frame

X265 = ["-c:v", "libx265", "-preset", "slow", "-crf", "8", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1"]
KINDS = {
    # H.264, Rec.709. Plays anywhere
    "mp4": (".mp4", "nv12", ("bt709", "bt709", "bt709"),
            ["-c:v", "libx264", "-preset", "slow", "-crf", "8", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]),
    # 10-bit HEVC, Display P3
    "sdr": ("_SDR.mov", "p010le", ("smpte432", "bt709", "bt709"),
            [*X265, "-x265-params", "log-level=error:range=limited:colorprim=smpte432:transfer=bt709:colormatrix=bt709"]),
    # 10-bit HEVC, BT.2020 and PQ. The light levels are the intended ones, not measured from the frames
    "hdr": ("_HDR.mov", "p010le", ("bt2020", "smpte2084", "bt2020nc"),
            [*X265, "-x265-params", "log-level=error:range=limited:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc:hdr10=1:"
             "master-display=G(13250,34500)B(7500,3000)R(34000,16000)WP(15635,16450)L(10000000,1):max-cll=750,60"]),
    # A small square loop with no background, for web pages: 10-bit AVIF, Display P3. The colour and the alpha are separate
    # streams. Full colour detail (4:4:4) matters here: halving it, as most videos do, smears the small pink and blue balls
    "small": ("_small.avif", "rgba64le", None,
              ["-filter_complex", "[0:v]split[a][b];"
               "[a]scale=out_color_matrix=bt709:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuv444p10le,"
               "setparams=range=pc:color_primaries=smpte432:color_trc=iec61966-2-1:colorspace=bt709[colour];"
               "[b]alphaextract,format=gray10le,setparams=range=pc:colorspace=bt709[alpha]",
               "-map", "[colour]", "-map", "[alpha]", "-c:v", "libaom-av1", "-b:v", "0", "-cpu-used", "4", "-row-mt", "1",
               "-loop", "0", "-f", "avif"]),
}
SMALL = 1120, 30, 15e6          # pixels across (twice the README's 560, for sharp screens), frames a second, and most bytes


def program():
    """ffmpeg from the PATH, or the copy in the imageio-ffmpeg package."""
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        return None


def make(frames, out, preset, kind, crf=28):
    """One video. crf is the quality of the small one, where lower is better. It goes up if the file is too big."""
    if not program():
        sys.exit("ffmpeg isn't installed, or isn't on the PATH. It's needed to make videos: run pip install imageio-ffmpeg, "
                 "or see https://ffmpeg.org/download.html")
    ending, pixels, colours, codec = KINDS[kind]
    out = out.with_name(out.name + ending)
    part = out.with_name("part_" + out.name)
    (w, h), fps, supersample = preset["size"], preset["fps"], preset["supersample"]
    everything, before, picture = frames, [], lambda path: video_frame(path, supersample, kind)
    if kind == "small":
        w = h = min(SMALL[0], h)
        step = max(round(fps / SMALL[1]), 1)
        frames, fps = frames[::step], fps / step
        picture = lambda path: np.rint(small_frame(path, supersample, w) * 65535).astype("<u2").tobytes()
        codec = ["-crf", str(crf), *codec]
        still = np.rint(small_frame(frames[0], supersample, w) * 255).astype("u1")      # for browsers that can't play it well
        Image.fromarray(still).save(out.with_suffix(".png"), icc_profile=display_p3())
    else:
        before = ["-color_range", "tv", "-color_primaries", colours[0], "-color_trc", colours[1], "-colorspace", colours[2]]
        codec = [*codec, "-g", str(fps), *before]
    ffmpeg = subprocess.Popen(
        [program(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", pixels, "-s", f"{w}x{h}", "-r", str(fps),
         *before, "-i", "-", *codec, str(part)], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(2) as pool:
        for i in range(0, len(frames), 4):          # a few at a time, so memory stays small
            for frame in pool.map(picture, frames[i:i + 4]):
                ffmpeg.stdin.write(frame)
            print(f"{out.name}: {min(i + 4, len(frames))} of {len(frames)} frames", flush=True)
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        sys.exit("ffmpeg failed")
    if kind == "small" and part.stat().st_size > SMALL[2] and crf < 40:
        print(f"that came to {part.stat().st_size / 1e6:.0f} MB, so making it again a little smaller")
        return make(everything, out.with_name(out.name.removesuffix(ending)), preset, kind, crf + 4)
    part.replace(out)
    print("wrote", out)
