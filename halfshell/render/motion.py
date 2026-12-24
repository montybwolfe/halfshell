"""How the balls turn, and how they shrink away at the cut."""
import numpy as np


def turn(pos, turns, t):
    """Positions at time t, where t runs from 0 to 1 over the loop. Each ball makes a whole number of turns."""
    a = 2 * np.pi * turns * t
    return np.stack([pos[:, 0] * np.cos(a) - pos[:, 1] * np.sin(a),
                     pos[:, 0] * np.sin(a) + pos[:, 1] * np.cos(a), pos[:, 2]], 1)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def shown_size(pos, radius, turns, atom):
    """Each ball's size as a share of its full size: 1 away from the cut, 0 inside it.

    The cut is a fixed wedge and the balls orbit through it. They shrink away over `fade` seconds of travel, or over
    about half a ball radius if that is longer. Balls narrower than `smallest` aren't drawn: they'd only look like specks.
    """
    cut = atom["cut"]
    axis = np.hypot(pos[:, 0], pos[:, 1])
    angle = np.arctan2(pos[:, 1], pos[:, 0]) - np.radians(cut["centre"])
    outside = np.abs((angle + np.pi) % (2 * np.pi) - np.pi) - np.radians(cut["half_width"])
    distance = np.where(outside > np.pi / 2, axis, axis * np.sin(np.clip(outside, -np.pi / 2, np.pi / 2)))
    travel = np.abs(turns) * 2 * np.pi / atom["motion"]["seconds"] * axis * cut["fade"]
    t = (distance + .15 * radius) / np.maximum(.6 * radius, travel)
    moving, still = smooth((t - .3) / .7), smooth(t)
    f = np.where(turns == 0, still * (still >= .5), moving)     # balls that never move are either in or out
    return f * (f * 2 * radius >= cut["smallest"])
