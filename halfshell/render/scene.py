"""Builds the scene and renders it. Runs inside Blender, started by render.py with a job file.

The scene is built afresh for every frame, so a frame comes out the same whether it's rendered alone or in a run.
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfshell.render.colour import from_p3, from_rec709
from halfshell.render.motion import shown_size, turn


def add(name, thing):
    ob = bpy.data.objects.new(name, thing)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def node(tree, kind, inputs={}, **props):
    """Add a node. An input can be a value or another node's output socket."""
    n = tree.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    for k, v in inputs.items():
        if isinstance(v, bpy.types.NodeSocket):
            tree.links.new(v, n.inputs[k])
        else:
            n.inputs[k].default_value = v
    return n


def math_node(tree, operation, a, b, **props):
    return node(tree, "ShaderNodeMath", {0: a, 1: b}, operation=operation, **props).outputs[0]


def empty_tree(owner):
    owner.use_nodes = True
    owner.node_tree.nodes.clear()
    return owner.node_tree


def per_ball(tree, name):
    return node(tree, "ShaderNodeAttribute", attribute_name=name, attribute_type="INSTANCER")


def finish(tree, colour, f):
    """Three finishes, picked per ball by its random number `s`: lacquer, satin pearl, and tinted glass."""
    s = per_ball(tree, "s").outputs["Fac"]
    glass = math_node(tree, "GREATER_THAN", s, 1 - f["glass"])
    pearl = math_node(tree, "LESS_THAN", s, f["pearl"])

    def by_finish(lacquer_value, pearl_value):
        return node(tree, "ShaderNodeMapRange", {0: pearl, 1: 0., 2: 1., 3: lacquer_value, 4: pearl_value}).outputs[0]

    solid = node(tree, "ShaderNodeBsdfPrincipled", {
        "Base Color": colour, "Roughness": by_finish(*f["roughness"]), "Metallic": by_finish(0., f["metallic"]),
        "IOR": 1.5, "Specular IOR Level": f["specular"],
        "Subsurface Weight": f["subsurface"], "Subsurface Radius": f["subsurface_radius"], "Subsurface Scale": f["subsurface_scale"],
        "Coat Weight": 1., "Coat Roughness": by_finish(*f["coat_roughness"]), "Coat IOR": 1.55})
    solid.subsurface_method = "RANDOM_WALK"
    clear = node(tree, "ShaderNodeBsdfPrincipled", {
        "Base Color": colour, "Roughness": .03, "Transmission Weight": f["transmission"], "IOR": 1.42})
    mixed = node(tree, "ShaderNodeMixShader", {0: glass, 1: solid.outputs[0], 2: clear.outputs[0]})
    node(tree, "ShaderNodeOutputMaterial", {0: mixed.outputs[0]})


def ball_object(name, pos, attributes, material, parent):
    """One point per ball, each drawn as an instance of a smooth sphere."""
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(pos))
    mesh.vertices.foreach_set("co", pos.ravel())
    for key, values in attributes.items():
        if values.ndim == 2:
            mesh.attributes.new(key, "FLOAT_COLOR", "POINT").data.foreach_set("color", values.astype("f4").ravel())
        else:
            mesh.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", values.astype("f4"))
    ob = add(name, mesh)
    ob.parent = parent
    group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        group.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
    sphere = node(group, "GeometryNodeMeshIcoSphere", {"Radius": 1., "Subdivisions": 5})
    smooth = node(group, "GeometryNodeSetShadeSmooth", {0: sphere.outputs[0]})
    painted = node(group, "GeometryNodeSetMaterial", {"Geometry": smooth.outputs[0], "Material": material})
    size = node(group, "GeometryNodeInputNamedAttribute", {"Name": "radius"}, data_type="FLOAT")
    instances = node(group, "GeometryNodeInstanceOnPoints", {
        "Points": node(group, "NodeGroupInput").outputs[0], "Instance": painted.outputs[0], "Scale": size.outputs[0]})
    node(group, "NodeGroupOutput", {0: instances.outputs[0]})
    ob.modifiers.new("balls", "NODES").node_group = group
    return ob


def featured_balls(atom, balls, parent):
    """Coloured by distance from the nucleus: brightest at the density's peak, darker at the inner edge and the skin."""
    look = atom["featured"]
    h = np.linalg.norm(balls["pos"], axis=1)
    tint = balls["tint"].astype("f4")
    peak = look["peak"]
    width = np.where(h < peak["radius"], peak["inner"], peak["outer"])
    c = peak["floor"] + (1 - peak["floor"]) * np.exp(-((h - peak["radius"]) / width) ** 2)
    c = np.clip(c + look["variation"] * (tint - .5) * 2, 0, 1)

    material = bpy.data.materials.new("featured")
    tree = empty_tree(material)
    ramp = node(tree, "ShaderNodeValToRGB", {0: per_ball(tree, "c").outputs["Fac"]})
    dark, mid, pale = (np.array(look[k]) for k in ("dark", "mid", "pale"))
    stops = ramp.color_ramp.elements
    stops[0].color = from_p3(dark)
    stops[1].position, stops[1].color = 1, from_p3(pale)
    for place, colour in zip(look["stops"], (dark * .75 + mid * .25, mid * .72, mid)):
        stops.new(place).color = from_p3(colour)
    finish(tree, ramp.outputs[0], look["finish"])
    return ball_object("featured", balls["pos"], dict(radius=balls["radius"], c=c, s=(tint * 97.31) % 1), material, parent)


def other_balls(atom, balls, parent):
    look = atom["others"]
    tint = balls["tint"]
    h = np.linalg.norm(balls["pos"], axis=1) + .09 * (tint - .5)
    radii = [r for r, _ in look["ramp"]]
    ramp = np.array([np.maximum(from_p3(c), 1e-5) for _, c in look["ramp"]])
    colour = np.ones((len(tint), 4), "f4")
    for i in range(3):
        colour[:, i] = np.exp(np.interp(h, radii, np.log(ramp[:, i]))) * (.60 + .80 * tint)
    colour[:, 1] *= 1 + look["cyan"] * ((tint * 3.7) % 1) * np.clip((h - 1.15) / .5, 0, 1)

    material = bpy.data.materials.new("others")
    tree = empty_tree(material)
    finish(tree, per_ball(tree, "col").outputs["Color"], look["finish"])
    return ball_object("others", balls["pos"], dict(radius=balls["radius"], col=colour, s=(tint * 7.3) % 1), material, parent)


def area_light(settings, featured):
    lamp = bpy.data.lights.new(settings["name"], "AREA")
    lamp.shape = settings.get("shape", "RECTANGLE")
    lamp.size, lamp.size_y = settings["size"]
    lamp.energy = settings["watts"]
    lamp.color = from_rec709(settings["colour"])[:3]
    ob = add(settings["name"], lamp)
    ob.location = settings["position"]
    ob.rotation_euler = (-Vector(settings["position"])).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    ob.visible_glossy = settings.get("reflected", True)
    if settings.get("featured_only"):
        only = bpy.data.collections.new(settings["name"])
        only.objects.link(featured)
        ob.light_linking.receiver_collection = only
    if settings.get("soft"):        # fade to nothing at the edges
        tree = empty_tree(lamp)
        across = node(tree, "ShaderNodeSeparateXYZ", {0: node(tree, "ShaderNodeNewGeometry").outputs["Parametric"]})
        fade = [math_node(tree, "MULTIPLY", math_node(tree, "MULTIPLY", u, math_node(tree, "SUBTRACT", 1., u)), 6.)
                for u in across.outputs[:2]]
        glow = node(tree, "ShaderNodeEmission", {1: math_node(tree, "MULTIPLY", *fade)})
        node(tree, "ShaderNodeOutputLight", {0: glow.outputs[0]})


def nucleus(settings):
    """A point light, and a soft-edged spark that only the camera sees."""
    lamp = bpy.data.lights.new("nucleus", "POINT")
    lamp.energy = settings["watts"]
    lamp.shadow_soft_size = settings["light_radius"]
    lamp.color = from_rec709(settings["light_colour"])[:3]
    ob = add("nucleus", lamp)
    ob.visible_camera = ob.visible_glossy = False

    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=settings["radius"])
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    material = bpy.data.materials.new("nucleus")
    tree = empty_tree(material)
    edge = node(tree, "ShaderNodeLayerWeight", {0: .5}).outputs["Facing"]
    middle = math_node(tree, "SUBTRACT", 1., edge)
    spark = math_node(tree, "POWER", middle, settings["falloff"])
    halo = settings["halo"]
    skirt = math_node(tree, "MULTIPLY", math_node(tree, "POWER", middle, halo["falloff"]), halo["strength"])
    opaque = math_node(tree, "MULTIPLY", spark, settings["solid"], use_clamp=True)
    core = node(tree, "ShaderNodeMixShader", {
        0: opaque, 1: node(tree, "ShaderNodeBsdfTransparent").outputs[0],
        2: node(tree, "ShaderNodeEmission", {0: from_rec709(settings["colour"]), 1: settings["strength"]}).outputs[0]})
    glow = node(tree, "ShaderNodeEmission", {0: from_rec709(halo["colour"]), 1: skirt})
    node(tree, "ShaderNodeOutputMaterial", {0: node(tree, "ShaderNodeAddShader", {0: core.outputs[0], 1: glow.outputs[0]}).outputs[0]})
    ob.data.materials.append(material)
    for ray in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(ob, "visible_" + ray, False)


def world(ambient):
    """Black to the camera, and a trace of light for everything else."""
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    tree = empty_tree(w)
    camera_ray = node(tree, "ShaderNodeLightPath").outputs["Is Camera Ray"]
    light = node(tree, "ShaderNodeBackground", {0: from_rec709(ambient["colour"]), 1: ambient["strength"]})
    black = node(tree, "ShaderNodeBackground", {0: (0., 0., 0., 1.), 1: 1.})
    node(tree, "ShaderNodeOutputWorld", {0: node(tree, "ShaderNodeMixShader", {0: camera_ray, 1: light.outputs[0], 2: black.outputs[0]}).outputs[0]})


def camera(settings):
    cam = bpy.data.cameras.new("camera")
    ob = add("camera", cam)
    up = math.radians(settings["elevation"])
    ob.location = (0, -settings["distance"] * math.cos(up), settings["distance"] * math.sin(up))
    ob.rotation_euler = (math.pi / 2 - up, 0, 0)
    cam.lens = settings["lens"]
    cam.dof.use_dof = True
    cam.dof.focus_distance = settings["distance"] + settings["focus"]
    cam.dof.aperture_fstop = settings["fstop"]
    bpy.context.scene.camera = ob


def pick_device():
    """The first kind of graphics card that Cycles can use here, or the processor."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:           # not in this build of Blender
            continue
        prefs.refresh_devices()
        cards = [d for d in prefs.devices if d.type == kind]
        if cards:
            for d in prefs.devices:
                d.use = d.type == kind
            return "GPU", f"{kind}: {', '.join(d.name for d in cards)}"
    return "CPU", "processor"


def render_settings(scene, preset, seed, device):
    r, c = scene.render, scene.cycles
    r.engine = "CYCLES"
    c.device = device
    r.resolution_x, r.resolution_y = (n * preset["supersample"] for n in preset["size"])
    r.resolution_percentage = 100
    r.use_motion_blur = False
    r.film_transparent = False
    r.use_compositing = r.use_sequencer = False
    c.seed = seed
    c.samples = preset["samples"]
    c.use_adaptive_sampling = True
    c.adaptive_threshold = preset["threshold"]
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = device == "GPU"
    c.max_bounces = preset["bounces"]
    c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 6, 6, 12, 8
    c.sample_clamp_direct, c.sample_clamp_indirect = 8, 12
    c.pixel_filter_type = "BLACKMAN_HARRIS"
    c.filter_width = 1.5
    c.use_auto_tile = False
    scene.view_settings.view_transform = "Standard"
    image = r.image_settings
    image.file_format, image.color_mode, image.color_depth, image.exr_codec = "OPEN_EXR", "RGB", "16", "ZIP"


def build(atom, preset, balls, t):
    """Set up everything for time t, and return what it will render on."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    device, device_name = pick_device()         # after the line above, which resets the choice to the processor
    bpy.ops.wm.set_working_color_space(working_space="Linear Rec.2020", convert_colors=False)
    tilt = add("tilt", None)
    tilt.rotation_euler = (0, math.radians(atom["camera"]["tilt"]), 0)
    if not preset["subsurface"]:
        atom["featured"]["finish"]["subsurface"] = atom["others"]["finish"]["subsurface"] = 0.

    pos = turn(balls["pos"].astype(float), balls["turns"].astype(float), t).astype("f4")
    size = shown_size(pos.astype(float), balls["radius"], balls["turns"], atom)
    now = dict(balls, pos=pos, radius=balls["radius"] * size)
    pink = balls["subshell"] == atom["placement"]["featured"]
    shown = [{k: v[which & (size > 0)] for k, v in now.items()} for which in (pink, ~pink)]

    featured = featured_balls(atom, shown[0], tilt)
    for light in atom["lights"]:
        area_light(light, featured)
    other_balls(atom, shown[1], tilt)
    nucleus(atom["nucleus"])
    world(atom["ambient"])
    camera(atom["camera"])
    render_settings(bpy.context.scene, preset, atom["seed"], device)
    return device_name


def main(job_file):
    with open(job_file, encoding="utf-8") as f:
        job = json.load(f)
    balls = dict(np.load(job["balls"]))
    for i, (t, path) in enumerate(job["frames"]):
        start = time.time()
        device = build(job["atom"], job["preset"], balls, t)
        if i == 0:
            print("halfshell: rendering on", device, flush=True)
        # write under another name, so a frame that was cut short can't pass for a finished one
        part = Path(path).with_name("part_" + Path(path).name)
        bpy.context.scene.render.filepath = str(part)
        bpy.ops.render.render(write_still=True)
        part.replace(path)
        print("halfshell: done", path, round(time.time() - start, 2), flush=True)


main(sys.argv[-1])
