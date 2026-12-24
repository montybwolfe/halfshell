"""Makes the videos from finished frames, with ffmpeg."""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from halfshell.render.finish import video_frame

X265 = ["-c:v", "libx265", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1"]
KINDS = {
    # H.264, Rec.709. Plays anywhere
    "mp4": (".mp4", "nv12", ("bt709", "bt709", "bt709"),
            ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]),
    # 10-bit HEVC, Display P3
    "sdr": ("_SDR.mov", "p010le", ("smpte432", "bt709", "bt709"),
            [*X265, "-x265-params", "log-level=error:range=limited:colorprim=smpte432:transfer=bt709:colormatrix=bt709"]),
    # 10-bit HEVC, BT.2020 and PQ. The light levels are the intended ones, not measured from the frames
    "hdr": ("_HDR.mov", "p010le", ("bt2020", "smpte2084", "bt2020nc"),
            [*X265, "-x265-params", "log-level=error:range=limited:colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc:hdr10=1:"
             "master-display=G(13250,34500)B(7500,3000)R(34000,16000)WP(15635,16450)L(10000000,1):max-cll=750,60"]),
}


def make(frames, out, preset, kind):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg isn't installed, or isn't on the PATH. It's needed to make videos: https://ffmpeg.org/download.html")
    ending, pixels, (primaries, curve, matrix), codec = KINDS[kind]
    out = out.with_name(out.name + ending)
    w, h = preset["size"]
    tags = ["-color_range", "tv", "-color_primaries", primaries, "-color_trc", curve, "-colorspace", matrix]
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", pixels, "-s", f"{w}x{h}", "-r", str(preset["fps"]),
         *tags, "-i", "-", *codec, "-g", str(preset["fps"]), *tags, str(out)], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(2) as pool:
        for i in range(0, len(frames), 4):          # a few at a time, so memory stays small
            for frame in pool.map(lambda f: video_frame(f, preset["supersample"], kind), frames[i:i + 4]):
                ffmpeg.stdin.write(frame)
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        sys.exit("ffmpeg failed")
    print("wrote", out)
