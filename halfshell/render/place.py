"""Scatter the balls from the calculated densities, then push them apart until none overlap.

The (R, z) half-plane is divided into streams. All the balls in a stream turn together, by 1/N of a turn in one loop, and
repeat N times round the axis. So the last frame leads into the first, and yet the flow can be much slower than one
whole turn. The featured layer follows the net current of its electrons, which runs one way only. The other shells carry
hardly any, and their slow drift is there for looks.

The packing amplifies the smallest differences. The same seed gives another arrangement if the orbitals are recalculated,
and can under another numpy or scipy version. That's why the finished positions are saved in data/.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree

from halfshell.settings import LAYERS, ang, data, layer_of

STEP = .008         # the grid of the half-plane, in drawn units
SIZE = 2.6          # how far out it reaches, both in R and either way in z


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
        self.layer = np.array([LAYERS.index(layer_of(atom, n)) for n in self.names])
        self.l = np.array([ang(n) for n in self.names])
        self.r = orbitals["r"]
        density = [(self.r * orbitals[n]) ** 2 for n in self.names]
        self.density = [d / np.trapezoid(d, self.r) for d in density]
        # m of each electron. A full subshell has every m equally, so one of each will do
        self.ms = [sorted(atom["physics"]["open_shell_m"].get(n, range(-l, l + 1))) for n, l in zip(self.names, self.l)]

    def trim(self, h, i):
        """Subshell i thins out gradually at its edges."""
        return (np.clip((self.edge[i] + self.taper[i] - h) / (2 * self.taper[i]), 0, 1)
                * np.clip((h - self.inner[i]) / .14, 0, 1))


def scatter(sub, clear, rng):
    """Random points drawn from each subshell's density, and which subshell each one is from."""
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
    return np.concatenate(points), np.repeat(np.arange(len(points)), [len(p) for p in points])


def net_current(atom, cos):
    """The featured electrons' net current and their density at an angle, each up to the same constant.

    Every electron adds m |Y_l^m|^2 to the current. For a pair with opposite m, that cancels.
    """
    s = atom["placement"]["featured"]
    ms = atom["physics"]["open_shell_m"][s]
    each = [np.interp(cos, COS, ANGULAR[ang(s), abs(m)]) for m in ms]
    return sum(m * y for m, y in zip(ms, each)), sum(each)


def streams(atom, sub):
    """For each cell of the half-plane, its layer and how many times that part repeats round the axis."""
    place, motion = atom["placement"], atom["motion"]
    repeats = motion["repeats"]
    R, z = np.meshgrid(np.arange(0, SIZE, STEP) + STEP / 2, np.arange(-SIZE, SIZE, STEP) + STEP / 2, indexing="ij")
    h = np.hypot(R, z)
    height, width, mixing = place["uneven"]
    bumps = gaussian_filter(np.random.default_rng(5).normal(size=(2, *h.shape)), (0, *[width / STEP] * 2))
    bumps /= bumps.std()

    # The layers' edges are uneven, so that balls don't line up in sheets along them. -1 is the gap between layers
    edge = h + height * bumps[0]
    (low, high), gap = place["shell"], place["gap"] / 2
    layer = np.select([edge < low - gap, edge < low + gap, edge < high - gap, edge < high + gap], [0, -1, 1, -1], 2)

    # How fast the net current turns: current / density / R^2, in real distances. Then squeezed, and averaged over shells
    # about the nucleus, so the streams are one inside another. Where an edge between two streams met the surface, balls
    # lined up along it
    current, density = net_current(atom, z / (h + 1e-9))
    r = ((h + 1e-9) / sub.scale) ** (1 / sub.stretch)
    rate = np.abs(current) / density / (r * np.maximum(R / (h + 1e-9), 1e-3)) ** 2
    k = layer == 1
    log_turn = np.log((rate[k] / np.median(rate[k])) ** motion["contrast"] * motion["degrees"] * np.exp(mixing * bumps[1][k]))
    shell = np.maximum(np.round((h + place["nested"] * bumps[0]) / .02), 0).astype(int)[k]
    mean = np.bincount(shell, log_turn * R[k]) / np.maximum(np.bincount(shell, R[k]), 1e-9)
    choices = np.array(repeats["featured"])

    n = np.where(R < .3, repeats["pole"], repeats["outer"])
    n[layer == 0] = np.where(R <= .12, 3, repeats["core"])[layer == 0]
    n[k] = choices[np.abs(np.log(360 / choices[None]) - mean[shell][:, None]).argmin(1)]
    return layer, n


class Balls:
    """The balls being placed: one of each set of repeats. Every array has a value for each ball."""

    def __init__(self, layer, repeats, **arrays):
        self.layer, self.repeats = layer, repeats
        self.stream = layer * 100 + repeats
        self.arrays = arrays
        # distance to the nearest cell in another stream, and which cell that is
        self.dist, self.toward = np.empty(layer.shape), np.empty((2, *layer.shape), int)
        for v in np.unique(self.stream):
            k = self.stream == v
            d, i = distance_transform_edt(k, return_indices=True)
            self.dist[k], self.toward[:, k] = d[k] * STEP, i[:, k]

    def __getattr__(self, name):
        try:
            return self.__dict__["arrays"][name]
        except KeyError:
            raise AttributeError(name) from None

    def __len__(self):
        return len(self.arrays["p"])

    def keep(self, k):
        self.arrays = {name: v[k] for name, v in self.arrays.items()}

    def add(self, **arrays):
        self.arrays = {name: np.concatenate([v, arrays[name]]) for name, v in self.arrays.items()}

    def cell(self, p):
        R = np.hypot(p[:, 0], p[:, 1])
        return (np.clip((R / STEP).astype(int), 0, self.layer.shape[0] - 1),
                np.clip(((p[:, 2] + SIZE) / STEP).astype(int), 0, self.layer.shape[1] - 1))

    def everyone(self):
        """Every ball with its repeats round the axis, and which ball each is a copy of. The balls themselves come first."""
        n = self.n
        i = np.concatenate([np.where(n > j)[0] for j in range(n.max())])
        j = np.concatenate([np.full((n > j).sum(), j) for j in range(n.max())])
        a = 2 * np.pi * j / n[i]
        x, y = self.p[i, 0], self.p[i, 1]
        return np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), self.p[i, 2]], 1), i

    def close(self, reach):
        """Pairs within reach in the same stream: a ball, what it's near, whose copy that is, and how far apart they are."""
        full, i = self.everyone()
        a, b = cKDTree(full).query_pairs(reach, output_type="ndarray").T
        a, b = np.r_[a, b], np.r_[b, a]
        k = (a < len(self)) & (self.home[i[a]] == self.home[i[b]])
        a, b = a[k], b[k]
        d = full[a] - full[b]
        return a, i[b], d, np.linalg.norm(d, axis=1)

    def wall(self):
        """How far each ball pokes out of its stream, which way is back, its R, and whether it's still inside."""
        c = self.cell(self.p)
        R = np.hypot(self.p[:, 0], self.p[:, 1])
        same = self.stream[c] == self.home
        t = self.toward[:, c[0], c[1]]
        v = np.stack([R, self.p[:, 2]], 1) - np.stack([(t[0] + .5) * STEP, (t[1] + .5) * STEP - SIZE], 1)
        d = np.linalg.norm(v, axis=1) + 1e-9
        inside = np.where(same, d - STEP / 2, -self.radius)
        return self.radius * 1.03 + .004 - inside, v / d[:, None], R + 1e-9, same


def pack(balls, clear, reach, rng):
    """Push overlapping balls apart, and keep each one in its own stream."""
    for step in range(260):
        a, b, d, far = balls.close(reach)
        n, radius = len(balls), balls.radius
        far = far + 1e-9
        over = 1.02 * (radius[a] + radius[b]) - far
        k = over > 0
        a, d, far, over = a[k], d[k], far[k], over[k]
        push = d / far[:, None] * (over * .5)[:, None]
        move = np.stack([np.bincount(a, push[:, x], n) for x in range(3)], 1)
        p = balls.p + move / np.maximum(1, np.bincount(a, minlength=n) * .45)[:, None]
        h = np.linalg.norm(p, axis=1)
        p *= np.where(h < clear + radius, (clear + radius) / h, 1)[:, None]         # off the nucleus
        balls.arrays["p"] = p
        gap, v, R, same = balls.wall()
        if step in range(50, 200, 6):       # drop some of the most squeezed, and any that have strayed
            squeeze = np.bincount(a, over, n) / radius + 2 * np.maximum(gap, 0) / radius
            k = ~((squeeze > .25) & (rng.random(n) < .10 * np.minimum(squeeze, 2)) | ~same & (step > 80))
            balls.keep(k)
            gap, v, R = gap[k], v[k], R[k]
        u = v * (np.maximum(gap, 0) * .8)[:, None]
        p = balls.p
        p[:, 0] += u[:, 0] * p[:, 0] / R
        p[:, 1] += u[:, 0] * p[:, 1] / R
        p[:, 2] += u[:, 1]

    a, b, _, far = balls.close(reach)
    hit = far < balls.radius[a] + balls.radius[b]
    gap, _, _, same = balls.wall()
    bad = (gap > .03 * balls.radius + .004) | ~same
    for x, y in zip(a[hit], b[hit]):        # one of each pair that still overlaps
        if not bad[x] and not bad[y]:
            bad[max(x, y)] = True
    balls.keep(~bad)


def fill(balls, smallest, kind, furthest, reach, rng):
    """Put smaller balls in the holes left in the featured layer, mostly where its streams meet."""
    usual, before = np.median(balls.radius[balls.home // 100 == 1]), len(balls)
    room_in_layer = distance_transform_edt(balls.layer == 1) * STEP
    for v in np.unique(balls.stream[balls.layer == 1]).tolist() * 3:
        p = rng.uniform(-1, 1, (400000, 3)) * furthest
        c = balls.cell(p)
        k = (balls.layer[c] == 1) & (np.arctan2(p[:, 1], p[:, 0]) % (2 * np.pi) < 2 * np.pi / (v % 100))
        p = p[k]
        room = np.minimum(usual, (room_in_layer[c][k] - .004) / 1.03)
        # its own stream moves along with it, and anything else sweeps out a ring
        full, i = balls.everyone()
        mine = balls.home[i] == v
        d, j = cKDTree(full[mine]).query(p, 12)
        room = np.minimum(room, (d / 1.01 - balls.radius[i[mine]][j]).min(1))
        other = balls.home != v
        d, j = cKDTree(half_plane(balls.p[other])).query(half_plane(p), 60)
        room = np.minimum(room, (d / 1.01 - balls.radius[other][j]).min(1))
        order = np.argsort(-room)
        order = order[room[order] > smallest * usual]
        p, room = p[order], room[order]
        free, near = np.ones(len(p), bool), cKDTree(p)
        for x in range(len(p)):             # biggest first
            if free[x]:
                y = np.array(near.query_ball_point(p[x], 2.1 * usual))
                y = y[y > x]
                free[y[np.linalg.norm(p[y] - p[x], axis=1) < 1.01 * (room[x] + room[y])]] = False
        n, old = free.sum(), len(balls)
        balls.add(p=p[free], radius=room[free], kind=np.full(n, kind), n=np.full(n, v % 100), home=np.full(n, v))
        a, b, _, far = balls.close(reach)   # two new ones can still meet across the side of a sector
        hit = far < balls.radius[a] + balls.radius[b]
        k = np.ones(len(balls), bool)
        k[np.maximum(a[hit], b[hit])] = False
        k[:old] = True
        balls.keep(k)
    return len(balls) - before


def seal(balls, smallest, kind, furthest, rng):
    """More balls in the holes along the borders between the featured layer's streams, where a line of them shows as a crack.

    fill tries spots at random, which misses most of the holes that only just have room. This looks in one narrow band,
    and nudges each spot to where there's more.
    """
    usual, before = np.median(balls.radius[balls.home // 100 == 1]), len(balls)
    featured = balls.layer == 1
    kinds = np.unique(balls.stream[featured]).tolist()
    # distance to the second nearest stream, so it's small only along a border
    border = np.sort([distance_transform_edt(balls.stream != v) for v in kinds], 0)[min(1, len(kinds) - 1)] * STEP
    band = featured & (border < 1.2 * usual) if len(kinds) > 1 else featured & False
    if not band.any():
        return 0
    room_in_layer = distance_transform_edt(featured) * STEP
    for v in kinds * 2:
        n = v % 100
        full, i = balls.everyone()
        mine = balls.home[i] == v
        own, own_radius = cKDTree(full[mine]), balls.radius[i[mine]]
        other = balls.home != v
        rings, ring_radius = cKDTree(half_plane(balls.p[other])), balls.radius[other]

        def room(p):
            c = balls.cell(p)
            d, j = own.query(p, 10)
            e, k = rings.query(half_plane(p), 80)
            r = np.minimum((d / 1.01 - own_radius[j]).min(1), (e / 1.01 - ring_radius[k]).min(1))
            r = np.minimum(r, np.hypot(p[:, 0], p[:, 1]) * np.sin(np.pi / n) / 1.01)      # clear of its own copies
            return np.where(band[c], np.minimum(r, np.minimum(usual, (room_in_layer[c] - .004) / 1.03)), -1)

        a, R, z = rng.random(300000) * 2 * np.pi / n, furthest * np.sqrt(rng.random(300000)), rng.uniform(-furthest, furthest, 300000)
        p = np.stack([R * np.cos(a), R * np.sin(a), z], 1)
        space = room(p)
        k = space > -.3 * usual
        p, space = p[k], space[k]
        for reach in np.geomspace(.3, .03, 8) * usual:
            q = p + rng.normal(size=p.shape) * reach
            r = room(q)
            better = r > space
            p[better], space[better] = q[better], r[better]
        k = (space > smallest * usual) & (np.arctan2(p[:, 1], p[:, 0]) % (2 * np.pi) < 2 * np.pi / n)
        p, space = p[k], space[k]
        order = np.argsort(-space)
        p, space, m = p[order], space[order], len(order)
        turned = 2 * np.pi * np.arange(n) / n
        copies = np.concatenate([np.stack([p[:, 0] * np.cos(t) - p[:, 1] * np.sin(t), p[:, 0] * np.sin(t) + p[:, 1] * np.cos(t), p[:, 2]], 1)
                                 for t in turned])
        near, free = cKDTree(copies), np.ones(m, bool)
        for x in range(m):                  # biggest first
            if free[x]:
                y = np.array(near.query_ball_point(p[x], 2.1 * usual))
                y = y[y % m > x]
                free[(y % m)[np.linalg.norm(copies[y] - p[x], axis=1) < 1.01 * (space[x] + space[y % m])]] = False
        count = free.sum()
        balls.add(p=p[free], radius=space[free], kind=np.full(count, kind), n=np.full(count, n), home=np.full(count, v))
    return len(balls) - before


def half_plane(p):
    return np.stack([np.hypot(p[:, 0], p[:, 1]), p[:, 2]], 1)


def main(atom):
    place = atom["placement"]
    rng = np.random.default_rng(atom["seed"])
    sub = Subshells(atom, np.load(data(atom, "orbitals.npz")))
    layer, repeats = streams(atom, sub)
    p, kind = scatter(sub, place["clear"], rng)
    radius = sub.radius[kind] * np.exp(rng.normal(0, place["size_spread"], len(p))).clip(.6, 1.6)
    balls = Balls(layer, repeats, p=p, kind=kind, radius=radius)

    # keep each ball only in its own layer, and in the first of its repeats
    c = balls.cell(p)
    n = repeats[c]
    balls.arrays.update(n=n, home=balls.stream[c])
    balls.keep((layer[c] == sub.layer[kind]) & (np.arctan2(p[:, 1], p[:, 0]) % (2 * np.pi) < 2 * np.pi / n))
    reach = 2 * balls.radius.max() * 1.02
    pack(balls, place["clear"], reach, rng)
    tint = rng.random(len(balls))           # a random number per ball, for its colour and finish
    extra = np.random.default_rng(atom["seed"] + 1)
    filled = fill(balls, place["fill"], sub.names.index(place["featured"]), place["shell"][1] + .1, reach, extra) if place["fill"] else 0
    tint = np.r_[tint, extra.random(filled)]
    sealed = seal(balls, place["fill"], sub.names.index(place["featured"]), place["shell"][1] + .1, extra) if place["fill"] else 0
    tint = np.r_[tint, extra.random(sealed)]

    pos, i = balls.everyone()
    current = np.abs(net_current(atom, pos[:, 2] / np.linalg.norm(pos, axis=1))[0])
    np.savez(data(atom, "balls.npz"), pos=pos.astype("f4"), radius=balls.radius[i].astype("f4"), turns=(1 / balls.n[i]).astype("f4"),
             subshell=np.array(sub.names)[balls.kind[i]], layer=(balls.home[i] // 100).astype("i1"), tint=tint[i].astype("f4"),
             current=(current / np.abs(net_current(atom, COS)[0]).max()).astype("f4"))
    count = np.bincount(balls.home[i] // 100, minlength=3)
    print(f"{len(i)} balls: {count[1]} {place['featured']}, {count[0]} inside it, and {count[2]} outside")
