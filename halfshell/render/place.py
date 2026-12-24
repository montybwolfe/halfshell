"""Scatter the balls from the calculated densities, then push them apart until none overlap.

The (R, z) half-plane is divided into zones, and all the balls in a zone turn together, so nothing collides. A zone's m
is drawn from the local density of every subshell, and each ball in it is then given a subshell that has that m there.

The packing amplifies the smallest differences. The same seed gives another arrangement if the orbitals are recalculated,
and can under another numpy or scipy version. That's why the finished positions are saved in data/.
"""
import numpy as np
from scipy.spatial import cKDTree

from halfshell.settings import ang, data


def cumulative(f, x):
    c = np.concatenate([[0], np.cumsum(.5 * (f[1:] + f[:-1]) * np.diff(x))])
    return c / c[-1]


# |Y_l^m|^2 against cos(theta), each normalised to 1
COS = np.linspace(-1, 1, 4001)
SIN2 = 1 - COS * COS
ANGULAR = {
    (0, 0): 1 + 0 * COS,
    (1, 0): COS * COS, (1, 1): SIN2,
    (2, 0): (3 * COS * COS - 1) ** 2, (2, 1): COS * COS * SIN2, (2, 2): SIN2 * SIN2,
    (3, 0): (5 * COS ** 3 - 3 * COS) ** 2, (3, 1): SIN2 * (5 * COS * COS - 1) ** 2, (3, 2): SIN2 * SIN2 * COS * COS, (3, 3): SIN2 ** 3,
}
ANGULAR = {k: v / np.trapezoid(v, COS) for k, v in ANGULAR.items()}


class Subshells:
    """The subshells' densities, in drawn coordinates."""

    def __init__(self, atom, orbitals):
        p = atom["placement"]
        self.scale, self.stretch = p["scale"], p["stretch"]
        self.names = list(p["subshells"])
        rows = p["subshells"].values()
        self.balls = np.array([s["balls"] for s in rows], float)
        self.radius = np.array([s["radius"] for s in rows])
        self.edge = np.array([s["edge"] for s in rows])
        self.taper = np.array([s.get("taper", .12) for s in rows])
        self.inner = np.array([s.get("inner", -1.) for s in rows])
        self.l = np.array([ang(n) for n in self.names])
        self.r = orbitals["r"]
        density = [(self.r * orbitals[n]) ** 2 for n in self.names]
        self.density = [d / np.trapezoid(d, self.r) for d in density]
        # m of each electron. A full subshell has every m equally, so one of each will do
        self.ms = [sorted(atom["physics"]["open_shell_m"]) if n == p["featured"] else list(range(-l, l + 1))
                   for n, l in zip(self.names, self.l)]

    def trim(self, h, i):
        """Subshell i thins out gradually at its edges."""
        return (np.clip((self.edge[i] + self.taper[i] - h) / (2 * self.taper[i]), 0, 1)
                * np.clip((h - self.inner[i]) / .14, 0, 1))

    def share(self, h, cos):
        """Density of each subshell and m at drawn radius h: an array of points x subshells x 7."""
        r = (h / self.scale) ** (1 / self.stretch)
        w = np.zeros((len(h), len(self.names), 7))
        for i, ms in enumerate(self.ms):
            radial = self.balls[i] * np.interp(r, self.r, self.density[i]) / len(ms) * self.trim(h, i)
            for m in dict.fromkeys(ms):
                w[:, i, m + 3] = radial * ms.count(m) * np.interp(cos, COS, ANGULAR[self.l[i], abs(m)])
        return w


def scatter(sub, clear, rng):
    """Random points drawn from each subshell's density."""
    points = []
    for i, ms in enumerate(sub.ms):
        wanted = int(sub.balls[i])
        n = wanted * 3
        m = np.abs(rng.choice(np.array(ms), n))
        cos = np.empty(n)
        for a in range(4):
            k = m == a
            if k.any():
                cos[k] = np.interp(rng.random(k.sum()), cumulative(ANGULAR[sub.l[i], a], COS), COS)
        h = np.interp(rng.random(n), cumulative(sub.density[i], sub.r), sub.r) ** sub.stretch * sub.scale
        k = (rng.random(n) < sub.trim(h, i)) & (h > clear + sub.radius[i])
        h, cos = h[k][:wanted], cos[k][:wanted]
        phi = rng.random(len(h)) * 2 * np.pi
        sin = np.sqrt(1 - cos * cos)
        points.append(np.stack([h * sin * np.cos(phi), h * sin * np.sin(phi), h * cos], 1))
    return np.concatenate(points)


def make_zones(sub, points, size, max_turns, rng):
    """Zone centres in the (R, z) half-plane, with the m and the whole number of turns of each."""
    candidates = []
    for _ in range(7):
        angle = rng.uniform(-np.pi / 2, np.pi / 2, 3500)
        h = 2.5 * rng.random(3500) ** .8
        candidates.append(np.stack([h * np.cos(angle), h * np.sin(angle)], 1))
    candidates = np.concatenate(candidates)
    centres, n = np.empty_like(candidates), 0
    for c in candidates:
        if not n or ((centres[:n] - c) ** 2).sum(1).min() > np.clip(.42 * np.hypot(*c), .075, size) ** 2:
            centres[n] = c
            n += 1
    centres = centres[:n]
    h = np.hypot(*centres.T) + 1e-9
    share = sub.share(h, centres[:, 1] / h).sum(1) + 1e-12
    share /= share.sum(1, keepdims=True)
    m = np.array([rng.choice(7, p=w) - 3 for w in share])

    # Hand the zones out again, biggest first and layer by layer, each to the m that is owed the most balls there.
    count = np.bincount(cKDTree(centres).query(half_plane(points))[1], minlength=n) + .01
    owed = {}
    for i in np.argsort(-count):
        layer = owed.setdefault(int(np.searchsorted([.33, .62, .85, 1.1, 1.4], h[i])), np.zeros(7))
        layer += share[i] * count[i]
        a = int(np.argmax(np.where(share[i] > .03, layer * share[i] ** .5, -1e9)))
        layer[a] -= count[i]
        m[i] = a - 3

    # The true rate goes as m / R^2. This squeezes it into 1 to max_turns whole turns.
    rate = .8 * (abs(m) / np.maximum(centres[:, 0], .1) ** 2) ** .45
    return centres, m, np.sign(m) * np.clip(np.round(rate), 1, max_turns) * (m != 0)


def half_plane(p):
    return np.stack([np.hypot(p[:, 0], p[:, 1]), p[:, 2]], 1)


def main(atom):
    settings = atom["placement"]
    clear = settings["clear"]
    rng = np.random.default_rng(atom["seed"])
    sub = Subshells(atom, np.load(data(atom, "orbitals.npz")))
    p = scatter(sub, clear, rng)
    centres, zone_m, zone_turns = make_zones(sub, p, settings["zone"], atom["motion"]["max_turns"], rng)
    tree = cKDTree(centres)

    def label(p, zone):
        """Pick a subshell for each ball, among those that have the zone's m there."""
        h = np.linalg.norm(p, axis=1)
        m = zone_m[zone]
        w = sub.share(h, p[:, 2] / h)[np.arange(len(p)), :, m + 3]
        w = w + 1e-9 * (sub.l[None] >= abs(m)[:, None]) / (1 + abs(h[:, None] - 1))
        c = np.cumsum(w, 1)
        return (rng.random(len(p))[:, None] * c[:, -1:] > c).sum(1).clip(0, len(sub.names) - 1)

    n = len(p)
    kind = label(p, tree.query(half_plane(p))[1])
    radius = sub.radius[kind] * np.exp(rng.normal(0, settings["size_spread"], n)).clip(.6, 1.6)
    reach = 2 * radius.max()
    near = min(8, len(centres))
    for step in range(330):
        # push overlapping pairs apart
        a, b = cKDTree(p).query_pairs(reach * 1.02, output_type="ndarray").T
        d = p[a] - p[b]
        dist = np.linalg.norm(d, axis=1) + 1e-9
        overlap = 1.02 * (radius[a] + radius[b]) - dist
        k = overlap > 0
        a, b, d, dist, overlap = a[k], b[k], d[k], dist[k], overlap[k]
        push = (d / dist[:, None]) * (overlap * .5)[:, None]
        move = np.stack([np.bincount(a, push[:, j], n) - np.bincount(b, push[:, j], n) for j in range(3)], 1)
        touching = np.bincount(np.r_[a, b], minlength=n)
        p += move / np.maximum(1, touching * .45)[:, None]
        # keep them off the nucleus
        h = np.linalg.norm(p, axis=1)
        low = clear + radius
        p *= np.where(h < low, low / h, 1)[:, None]
        # find how far each ball pokes into a zone that turns at another rate
        axis = np.hypot(p[:, 0], p[:, 1]) + 1e-9
        dd, zone = tree.query(np.stack([axis, p[:, 2]], 1), near)
        differs = zone_turns[zone] != zone_turns[zone[:, :1]]
        to_edge = np.where(differs, (dd ** 2 - dd[:, :1] ** 2)
                           / (2 * np.linalg.norm(centres[zone] - centres[zone[:, :1]], axis=2) + 1e-9), 9.)
        j = to_edge.argmin(1)
        gap = 1.01 * radius - to_edge[np.arange(n), j]
        if step in range(60, 220, 8):       # drop some of the most squeezed balls
            squeeze = np.bincount(np.r_[a, b], np.r_[overlap, overlap], n) / radius + 2 * np.maximum(gap, 0) / radius
            tight = np.where(squeeze > .25)[0]
            if len(tight):
                keep = np.ones(n, bool)
                keep[tight[rng.random(len(tight)) < .10 * np.minimum(squeeze[tight], 2)]] = False
                p, radius, gap, zone, j, axis, kind = [v[keep] for v in (p, radius, gap, zone, j, axis, kind)]
                n = len(p)
        v = centres[zone[:, 0]] - centres[zone[np.arange(n), j]]
        v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        u = v * (gap * (gap > 0) * .8)[:, None]
        p[:, 0] += u[:, 0] * p[:, 0] / axis
        p[:, 1] += u[:, 0] * p[:, 1] / axis
        p[:, 2] += u[:, 1]

    # remove whatever still overlaps
    a, b = cKDTree(p).query_pairs(reach, output_type="ndarray").T
    hit = np.linalg.norm(p[a] - p[b], axis=1) < radius[a] + radius[b]
    bad = gap > .012 * radius
    bad[b[hit]] = True
    zone = tree.query(half_plane(p))[1]
    wrong = sub.l[kind] < abs(zone_m[zone])
    kind[wrong] = label(p, zone)[wrong]
    p, radius, kind, zone = p[~bad], radius[~bad], kind[~bad], zone[~bad]

    # featured balls first, then the rest
    featured = np.array(sub.names)[kind] == settings["featured"]
    order = np.r_[np.where(featured)[0], np.where(~featured)[0]]
    p, radius, kind, zone = p[order].astype("f4"), radius[order].astype("f4"), kind[order], zone[order]
    # a random number per ball, for its colour and finish. The blue balls have their own seed, chosen by eye
    tint = np.r_[rng.random(featured.sum()).astype("f4"), np.random.default_rng(4).random((~featured).sum())]
    keep = np.ones(len(p), bool)
    for spot in settings["strays"]:
        keep &= np.linalg.norm(p - np.array(spot), axis=1) > 1e-3
    np.savez(data(atom, "balls.npz"), pos=p[keep], radius=radius[keep], turns=zone_turns[zone][keep].astype("f4"),
             m=zone_m[zone][keep].astype("i1"), subshell=np.array(sub.names)[kind][keep], tint=tint[keep])
    print(f"{keep.sum()} balls, {featured.sum()} of them {settings['featured']}. "
          f"{bad.sum()} removed for overlapping, {(~keep).sum()} strays")
