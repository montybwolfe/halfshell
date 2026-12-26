"""How the balls turn, and how they shrink away at the cut."""
import numpy as np


def turn(pos, turns, t):
    """Positions at time t, where t runs from 0 to 1 over the loop.

    A ball turns by 1/N of a turn in one loop, and it has N - 1 copies spaced evenly round the axis. So by the end each
    one is where a copy of it began.
    """
    a = 2 * np.pi * turns * t
    return np.stack([pos[:, 0] * np.cos(a) - pos[:, 1] * np.sin(a),
                     pos[:, 0] * np.sin(a) + pos[:, 1] * np.cos(a), pos[:, 2]], 1)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def shown_size(pos, radius, layer, atom):
    """Each ball's size as a share of its full size: 1 away from the cut, 0 inside it.

    The cut is a fixed wedge, wider in the outer layer, and the balls drift through it. They shrink away over `fade` of
    their own radius. Balls narrower than `smallest` aren't drawn: they'd only look like specks.
    """
    cut = atom["cut"]
    outer = layer == 2
    centre = np.where(outer, cut["outer"]["centre"], cut["centre"])
    half_width = np.where(outer, cut["outer"]["half_width"], cut["half_width"])
    axis = np.hypot(pos[:, 0], pos[:, 1])
    angle = np.arctan2(pos[:, 1], pos[:, 0]) - np.radians(centre)
    outside = np.abs((angle + np.pi) % (2 * np.pi) - np.pi) - np.radians(half_width)
    distance = np.where(outside > np.pi / 2, axis, axis * np.sin(np.clip(outside, -np.pi / 2, np.pi / 2)))
    f = smooth(((distance + .15 * radius) / (cut["fade"] * radius) - .1) / .9)
    return f * (f * 2 * radius >= cut["smallest"])
