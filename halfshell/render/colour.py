"""Colour matrices (linear, D65) and transfer curves."""
import numpy as np

REC709_TO_2020 = np.array([[.627404, .329283, .043313], [.069097, .919540, .011362], [.016391, .088013, .895595]])
P3_TO_2020 = np.array([[.753833, .198597, .047570], [.045744, .941777, .012479], [-.001210, .017602, .983609]])


def from_rec709(c):
    """A Rec.709 colour in the scene's Rec.2020, with alpha."""
    return (*np.maximum(REC709_TO_2020 @ np.array(c, float), 0), 1.)


def from_p3(c):
    return (*np.maximum(P3_TO_2020 @ np.array(c, float), 0), 1.)


def srgb_encode(a):
    return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055).astype("f4")


def srgb_decode(a):
    return np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4).astype("f4")


def pq_encode(nits):
    """SMPTE ST 2084, the HDR curve."""
    y = np.power(np.clip(nits / 10000, 0, 1), .1593017578125, dtype="f4")
    return np.power((.8359375 + 18.8515625 * y) / (1 + 18.6875 * y), 78.84375, dtype="f4")
