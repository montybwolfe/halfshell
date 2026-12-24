"""Turns a rendered EXR into a finished picture or a video frame.

EXRs are linear Rec.2020, where 1.0 is normal white (203 nits). The tone curve comes before the shrink, which is what
keeps bright edges smooth. Anything that would round to black is made exactly black, so OLED pixels switch off.
"""
import struct

import numpy as np
import OpenEXR
from PIL import Image

from halfshell.render.colour import P3_TO_2020, REC709_TO_2020, pq_encode, srgb_decode, srgb_encode

KNEE = .4                       # the tone curve is straight up to here, then rolls off
PEAK = 750 / 203                # brightest HDR highlight, relative to normal white
TO_P3 = np.linalg.inv(P3_TO_2020).astype("f4").T
P3_TO_REC2020 = P3_TO_2020.astype("f4").T
P3_TO_REC709 = (np.linalg.inv(REC709_TO_2020) @ P3_TO_2020).astype("f4").T


def read(path):
    with OpenEXR.File(str(path)) as f:
        return f.channels()["RGB"].pixels.astype("f4")


def is_finished(path, shape):
    """Whether a frame is there, opens, and is the right size."""
    try:
        return path.exists() and read(path).shape == shape
    except Exception:           # OpenEXR raises several kinds for a damaged file
        return False


def grade(path, supersample, hdr=False):
    """The finished picture in Display P3 with the sRGB curve. HDR highlights go above 1."""
    a = np.maximum(np.maximum(read(path), 0) @ TO_P3, 0)
    brightest = a.max(-1, keepdims=True)
    toned = np.where(brightest > KNEE, KNEE + (1 - KNEE) * (1 - np.exp(-(brightest - KNEE) / (1 - KNEE))), brightest)
    if hdr:                     # the same picture, plus real highlights above normal white
        toned = toned + (PEAK - 1) * (1 - np.exp(-(np.maximum(brightest - 2, 0) / 3) ** 1.5))
    e = srgb_encode(a * (toned / np.maximum(brightest, 1e-6)))
    e[e.max(-1) < .6 / 255] = 0
    if supersample == 2:
        e = (e[::2, ::2] + e[1::2, ::2] + e[::2, 1::2] + e[1::2, 1::2]) * .25
    return e


def display_p3():
    """A small ICC profile for Display P3, so that viewers show the colours as intended."""
    def fixed(*values):
        return b"".join(struct.pack(">i", round(v * 65536)) for v in values)

    def text(s):
        s = s.encode("utf-16-be")
        return b"mluc" + struct.pack(">4xII2s2sII", 1, 12, b"en", b"US", len(s), 28) + s

    def xyz(*v):
        return b"XYZ \0\0\0\0" + fixed(*v)

    curve = b"para" + struct.pack(">4xHxx", 3) + fixed(2.4, 1 / 1.055, .055 / 1.055, 1 / 12.92, .04045)
    tags = {
        b"desc": text("Display P3"), b"cprt": text("Public domain"), b"wtpt": xyz(.96420, 1., .82491),
        b"chad": b"sf32\0\0\0\0" + fixed(1.04788, .02292, -.05022, .02959, .99048, -.01707, -.00925, .01508, .75168),
        b"rXYZ": xyz(.51512, .24120, -.00105), b"gXYZ": xyz(.29198, .69225, .04189), b"bXYZ": xyz(.15710, .06657, .78407),
        b"rTRC": curve, b"gTRC": curve, b"bTRC": curve}
    table, body = b"", b""
    start = 128 + 4 + 12 * len(tags)
    for name, content in tags.items():
        content += b"\0" * (-len(content) % 4)
        table += name + struct.pack(">II", start + len(body), len(content))
        body += content
    header = struct.pack(">I4xI4s4s4s6H4s", start + len(body), 0x04000000, b"mntr", b"RGB ", b"XYZ ", 2026, 1, 1, 0, 0, 0, b"acsp")
    header = header.ljust(68, b"\0") + fixed(.96420, 1., .82491)
    return header.ljust(128, b"\0") + struct.pack(">I", len(tags)) + table + body


def write_png(exr, png, supersample):
    e = grade(exr, supersample)
    rng = np.random.default_rng(1)
    dither = (rng.random(e.shape, "f4") - rng.random(e.shape, "f4")) / 255 * (e.max(-1, keepdims=True) > 0)
    pixels = np.rint(np.clip(e + dither, 0, 1).astype("f4") * 255).astype("u1")
    Image.fromarray(pixels).save(png, icc_profile=display_p3())


_noise = {}


def video_noise(h, w):
    """The same dither on every frame: it hides banding and never flickers."""
    if (h, w) not in _noise:
        rng = np.random.default_rng(100)
        _noise[h, w] = [rng.random(s, "f4") - rng.random(s, "f4") for s in ((h, w), (h // 2, w // 2, 2))]
    return _noise[h, w]


def video_frame(exr, supersample, kind):
    """One frame of 4:2:0 video as bytes: 10-bit P010 for "hdr" and "sdr", 8-bit NV12 for "mp4"."""
    e = grade(exr, supersample, hdr=kind == "hdr")
    noise_y, noise_c = video_noise(*e.shape[:2])
    lit = e.max(-1) > 0
    linear = srgb_decode(e)
    if kind == "hdr":           # BT.2020, PQ
        v, kr, kb = pq_encode(np.maximum(linear @ P3_TO_REC2020, 0) * 203.), .2627, .0593
    elif kind == "sdr":         # Display P3. macOS shows video with this tag using a gamma of 1.961
        v, kr, kb = np.power(np.minimum(linear, 1), 1 / 1.961, dtype="f4"), .2126, .0722
    else:                       # Rec.709, with the curve that screens and most players use
        v, kr, kb = srgb_encode(np.clip(linear @ P3_TO_REC709, 0, 1)), .2126, .0722
    y = v[..., 0] * kr + v[..., 1] * (1 - kr - kb) + v[..., 2] * kb
    c = np.stack([(v[..., 2] - y) / (2 * (1 - kb)), (v[..., 0] - y) / (2 * (1 - kr))], -1)
    # halve the colour resolution, sited on the left as video expects
    c = (c[0::2] + c[1::2]) * .5
    left, right = np.concatenate([c[:, :1], c[:, :-1]], 1), np.concatenate([c[:, 1:], c[:, -1:]], 1)
    lit_c = (lit[0::2, 0::2] | lit[1::2, 0::2] | lit[0::2, 1::2] | lit[1::2, 1::2])[..., None]
    c = (.25 * left + .5 * c + .25 * right)[:, 0::2] * lit_c
    step, dither, dtype = (1, 1, "u1") if kind == "mp4" else (4, 2, "<u2")
    y = np.clip(np.rint(step * (16 + 219 * y) + dither * noise_y * lit), step * 16, step * 235).astype(dtype)
    c = np.clip(np.rint(step * (128 + 224 * c) + dither * noise_c * lit_c), step * 16, step * 240).astype(dtype)
    if kind != "mp4":
        y, c = y << 6, c << 6
    return y.tobytes() + c.tobytes()
