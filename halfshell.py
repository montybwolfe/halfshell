"""Wallpapers of real atoms, built from quantum chemistry.

    python halfshell.py frame holmium                   one picture
    python halfshell.py loop holmium                    every frame of the loop, then a video
    python halfshell.py video holmium --format hdr      another video from the same frames

Holmium's orbitals and ball positions are already in data/. To work them out again:

    python halfshell.py orbitals holmium
    python halfshell.py compare holmium
    python halfshell.py place holmium

Results go in out/. An interrupted loop carries on where it stopped when you run it again.
"""
import argparse

from halfshell.settings import ROOT, load_atom, load_presets


def main():
    presets = load_presets()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    for name, text in dict(orbitals="calculate the orbitals", compare="compare them with published values", place="place the balls",
                           frame="render one picture", loop="render the loop and make a video",
                           video="make a video from a finished loop").items():
        c = commands.add_parser(name, help=text)
        c.add_argument("atom", choices=sorted(p.stem for p in (ROOT / "atoms").glob("*.toml")))
        if name in ("frame", "loop", "video"):
            c.add_argument("--preset", choices=list(presets), default="preview")
            c.add_argument("--width", type=int, help="make the picture smaller or larger than the preset does")
            c.add_argument("--samples", type=int, help="more is smoother and slower")
        if name == "frame":
            c.add_argument("--at", type=float, default=0, metavar="SECONDS", help="where in the loop (default 0)")
        if name == "loop":
            c.add_argument("--first", type=int, default=1, help="first frame to render")
            c.add_argument("--last", type=int, help="last frame to render")
        if name in ("loop", "video"):
            c.add_argument("--format", choices=["mp4", "sdr", "hdr", "all"], default="mp4",
                           help="mp4 plays anywhere; sdr and hdr are 10-bit HEVC, for Macs")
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
    preset = presets[args.preset]
    if args.width:
        w, h = preset["size"]
        preset["size"] = [args.width // 2 * 2, round(args.width * h / w / 2) * 2]
    if args.samples:
        preset["samples"] = args.samples
    if args.command == "frame":
        return render.frame(atom, args.preset, preset, args.at)
    kinds = ["mp4", "sdr", "hdr"] if args.format == "all" else [args.format]
    if args.command == "video" or render.loop(atom, args.preset, preset, args.first, args.last):
        render.videos(atom, args.preset, preset, kinds)


if __name__ == "__main__":
    main()
