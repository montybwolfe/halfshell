"""Wallpapers of real atoms, built from quantum chemistry.

    python halfshell.py check holmium                   is everything here that a render needs?
    python halfshell.py frame holmium                   one picture
    python halfshell.py time holmium --preset high      how long would the loop take on this computer?
    python halfshell.py loop holmium                    every frame of the loop, then a video
    python halfshell.py video holmium --format hdr      another video from the same frames

Holmium's orbitals and ball positions are already in data/. To work them out again:

    python halfshell.py orbitals holmium
    python halfshell.py compare holmium
    python halfshell.py place holmium

For another atom, copy atoms/holmium.toml and change it, then do every step up to a small picture:

    python halfshell.py build NAME

Results go in out/. An interrupted loop carries on where it stopped when you run it again.
"""
import argparse

from halfshell.settings import ROOT, data, load_atom, load_presets


def build(atom, preset):
    """Everything from the settings to a small picture. What's already in data/ is left alone."""
    from halfshell.physics import compare, orbitals
    from halfshell.render import place, render
    for command, step, made in (("orbitals", orbitals, "orbitals.npz"), ("compare", compare, "comparison.md"), ("place", place, "balls.npz")):
        if data(atom, made).exists():
            print(f"{command}: already done. To do it again: python halfshell.py {command} {atom['name']}")
        elif command == "compare" and not data(atom, "published.json").exists():
            print("compare: skipped, because there's no published.json to compare with")
        else:
            print(f"{command}:", flush=True)
            step.main(atom)
    render.frame(atom, "build", preset, 0)


def main():
    presets = load_presets()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    for name, text in dict(orbitals="calculate the orbitals", compare="compare them with published values", place="place the balls",
                           frame="render one picture", loop="render the loop and make a video",
                           video="make a video from a finished loop", check="check that this computer can render",
                           time="time some frames of the loop", build="do whatever is missing, then render a small picture").items():
        c = commands.add_parser(name, help=text)
        c.add_argument("atom", choices=sorted(p.stem for p in (ROOT / "atoms").glob("*.toml")))
        if name in ("frame", "loop", "video", "check", "time"):
            c.add_argument("--preset", choices=list(presets), default="preview")
            c.add_argument("--width", type=int, help="make the picture smaller or larger than the preset does")
            c.add_argument("--samples", type=int, help="more is smoother and slower")
        if name in ("loop", "check", "time"):
            c.add_argument("--gpu-only", action="store_true", help="stop if Blender can't use the graphics card")
        if name == "time":
            c.add_argument("--frames", type=int, default=10, help="how many to render (default 10)")
            c.add_argument("--minutes", type=float, default=15, help="stop after about this long (default 15)")
        if name == "frame":
            c.add_argument("--at", type=float, default=0, metavar="SECONDS", help="where in the loop (default 0)")
        if name == "loop":
            c.add_argument("--first", type=int, default=1, help="first frame to render")
            c.add_argument("--last", type=int, help="last frame to render")
        if name in ("loop", "video"):
            c.add_argument("--format", choices=["mp4", "sdr", "hdr", "small", "all"], default="mp4",
                           help="mp4 plays anywhere; sdr and hdr are 10-bit HEVC, for Macs; small is an AVIF "
                                "with no background, for web pages")
            c.add_argument("--allow-odd", action="store_true", help="make the videos even if a frame looks black or out of place")
    args = parser.parse_args()
    atom = load_atom(args.atom)

    if args.command == "orbitals":
        from halfshell.physics import orbitals
        return orbitals.main(atom)
    if args.command == "compare":
        from halfshell.physics import compare
        return compare.main(atom)
    if args.command == "place":
        from halfshell.render import place
        return place.main(atom)

    from halfshell.render import render
    if args.command == "build":
        return build(atom, dict(presets["preview"], size=[640, 360]))
    preset = presets[args.preset]
    if args.width:
        w, h = preset["size"]
        preset["size"] = [args.width // 2 * 2, round(args.width * h / w / 2) * 2]
    if args.samples:
        preset["samples"] = args.samples
    if args.command == "check":
        from halfshell import check
        raise SystemExit(not check.check(atom, args.preset, preset, args.gpu_only))
    if args.command == "time":
        from halfshell import check
        check.timing(atom, args.preset, preset, args.frames, args.minutes, args.gpu_only)
        return
    if args.command == "frame":
        return render.frame(atom, args.preset, preset, args.at)
    kinds = list(render.video.KINDS) if args.format == "all" else [args.format]
    if args.command == "video" or render.loop(atom, args.preset, preset, args.first, args.last, args.gpu_only):
        render.videos(atom, args.preset, preset, kinds, args.allow_odd)


if __name__ == "__main__":
    main()
