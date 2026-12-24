"""How the balls turn, and how they shrink away at the cut."""
import numpy as np


def turn(pos, turns, t):
    """Positions at time t, where t runs from 0 to 1 over the loop. Each ball makes a whole number of turns."""
    a = 2 * np.pi * turns * t
    return np.stack([pos[:, 0] * np.cos(a) - pos[:, 1] * np.sin(a),
                     pos[:, 0] * np.sin(a) + pos[:, 1] * np.cos(a), pos[:, 2]], 1)


def shown_size(pos, radius, turns, atom):
    """Each ball's size as a share of its full size: 1 away from the cut, 0 inside it.

    The cut is a fixed wedge and the balls orbit through it. They shrink over about one ball radius, or over `fade`
    seconds of travel if that is longer.
    """
    cut = atom["cut"]
    axis = np.hypot(pos[:, 0], pos[:, 1])
    angle = np.arctan2(pos[:, 1], pos[:, 0]) - np.radians(cut["centre"])
    outside = np.abs((angle + np.pi) % (2 * np.pi) - np.pi) - np.radians(cut["half_width"])
    distance = np.where(outside > np.pi / 2, axis, axis * np.sin(np.clip(outside, -np.pi / 2, np.pi / 2)))
    travel = np.abs(turns) * 2 * np.pi / atom["motion"]["seconds"] * axis * cut["fade"]
    f = np.clip((distance + .15 * radius) / np.maximum(.6 * radius, travel), 0, 1)
    f = f * f * (3 - 2 * f)
    f[(turns == 0) & (f < .5)] = 0          # balls that never move are either in or out
    f[f <= cut["hide_below"]] = 0
    return f
