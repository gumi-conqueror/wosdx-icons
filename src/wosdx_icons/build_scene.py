# The woslicer app icon in a retro skeuomorphic style: a waveform device with a plastic shell in
# the face color of the classic theme and a dark navy screen that shows the brand waveform.
# Blender runs this file; build_app.py starts it:
#   blender -b --factory-startup -P build_scene.py -- [--px N [--empty] | --res N] [--samples N] [out.png]
#   Without --px: the large render, --res pixels (2048 by default), with build/app/screen.png.
#   With --px N: the N pixel icon (N in BODY_PX). The screen edges fall on pixel edges, so each
#   pixel of build/app/screen_<N>px.png becomes exactly one icon pixel.
#   With --empty also: the empty device, with build/app/screen_<N>px_empty.png.
#   With --gui, and without -b: no render. The Blender window shows the scene, to read the code.
import argparse
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Blender has its own Python.
from wosdx_icons import BUILD, brand  # noqa: E402

WORK = BUILD / "app"


def arguments():
    """The arguments after `--` on the Blender command line, in any order."""
    parser = argparse.ArgumentParser(prog="build_scene.py")
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--px", type=int, default=0)
    size.add_argument("--res", type=int, default=2048)
    parser.add_argument("--empty", action="store_true")
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--samples", type=int)
    parser.add_argument("out", nargs="?")
    return parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


ARGS = arguments()
PX = ARGS.px
EMPTY = "_empty" if ARGS.empty else ""
GUI = ARGS.gui
RES = PX or ARGS.res
SAMPLES = ARGS.samples if ARGS.samples is not None else 1024 if PX else 256
OUT = os.path.abspath(ARGS.out) if ARGS.out else str(WORK / f"render_{PX or 'large'}{EMPTY}.png")
ELEV = math.radians(14)  # The camera looks down a little, so the top of the shell shows.
GLASS_W = 1.60  # Width of the screen glass: the world scale that all sizes share.

# Shell layouts of the pixel icons, in pixels: dark band around the screen, side frame, top
# frame, chin, visible top face, corner radius, bevel, and whether the chin has its parts.
# From 48 pixels on, the proportions are those of the large shell.
BODY_PX = {
    16: dict(ring=0, side=2, top=1, chin=3, depth=1, radius=1.5, bevel=0.5, details=False),
    24: dict(ring=1, side=2, top=2, chin=3, depth=2, radius=2.5, bevel=0.6, details=False),
    32: dict(ring=1, side=3, top=2, chin=4, depth=2, radius=3.0, bevel=0.8, details=False),
    48: dict(ring=2, side=3, top=3, chin=8, depth=4, radius=5.0, bevel=1.0, details=True),
    64: dict(ring=3, side=4, top=4, chin=11, depth=5, radius=7.0, bevel=1.4, details=True),
}

if PX:
    spec, body_px = brand.PIXEL[PX], BODY_PX[PX]
    GLASS_PX = brand.pixel_columns(spec)[1]
    P = GLASS_W / GLASS_PX  # World width of one pixel.
    V = P / math.cos(ELEV)  # World height of one pixel on the front face (the view compresses it).
    D = dict(glass_w=GLASS_W, glass_h=spec["rows"] * V, ring_x=body_px["ring"] * P,
             ring_z=body_px["ring"] * V, side=body_px["side"] * P, top=body_px["top"] * V,
             chin=body_px["chin"] * V, depth=body_px["depth"] * P / math.sin(ELEV),
             radius=body_px["radius"] * P, bevel=body_px["bevel"] * P, glass_r=0.3 * P,
             bulge=0.0, recess=0.03, details=body_px["details"])
else:
    D = dict(glass_w=GLASS_W, glass_h=1.20, ring_x=0.09, ring_z=0.09, side=0.16, top=0.16,
             chin=0.40, depth=0.80, radius=0.24, bevel=0.05, glass_r=0.10, bulge=0.035,
             recess=0.08, details=True)

OPEN_W = D["glass_w"] + 2 * D["ring_x"]
OPEN_H = D["glass_h"] + 2 * D["ring_z"]
BODY_W = OPEN_W + 2 * D["side"]
BODY_H = OPEN_H + D["top"] + D["chin"]
OPEN_Z = D["chin"] + OPEN_H / 2  # Height of the screen opening center.
YF = -D["depth"] / 2  # The front face; the device faces -Y and stands on z = 0.

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
scene = bpy.context.scene
coll = scene.collection


# ---- Materials ----
def lin(c):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4  # noqa: E731
    return (f(c[0] / 255), f(c[1] / 255), f(c[2] / 255), 1.0)


def material(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:  # Blender 5 gives every material a node tree.
        m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]


def plastic(name, rgb, rough, coat):
    m, b = material(name)
    b.inputs["Base Color"].default_value = lin(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    return m


def glow(name, rgb, strength):
    m, b = material(name)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = lin(rgb)
    b.inputs["Emission Strength"].default_value = strength
    return m


M = dict(
    shell=plastic("shell", brand.FACE, 0.42, 0.35),
    recess=plastic("recess", (46, 49, 56), 0.55, 0.1),
    slot=plastic("slot", (34, 36, 41), 0.7, 0.0),
    knob=plastic("knob", (62, 65, 72), 0.35, 0.4),
    dot=plastic("dot", (225, 222, 214), 0.4, 0.2),
    led=glow("led", brand.AMBER, 6.0),
)
screen, b = material("screen")
tex = screen.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(str(WORK / (f"screen_{PX}px{EMPTY}.png" if PX else "screen.png")))
tex.interpolation = "Closest" if PX else "Cubic"
b.inputs["Base Color"].default_value = (0, 0, 0, 1)
screen.node_tree.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = 1.0  # With the Standard view, texture colors stay exact.
b.inputs["Specular IOR Level"].default_value = 0.0
b.inputs["Coat Weight"].default_value = 0.0 if PX else 0.4
b.inputs["Coat Roughness"].default_value = 0.2
M["screen"] = screen


# ---- Geometry ----
def rrect(w, h, r, cz, n=8):
    """Rounded rectangle outline in the XZ plane around x = 0, z = cz; n + 1 points per corner."""
    r = max(min(r, w / 2, h / 2), 1e-4)
    points = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, ccz = sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            points.append((cx + r * math.cos(a), ccz + r * math.sin(a)))
    return points


def finish(name, bm, mats, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def bevel(o, width, segments=5, weighted=False):
    md = o.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.harden_normals = width, segments, True
    md.limit_method = "WEIGHT" if weighted else "ANGLE"
    return md


def shell():
    """The shell: a rounded box with a rounded screen opening cut into the front."""
    outer = rrect(BODY_W, BODY_H, D["radius"], BODY_H / 2)
    inner = rrect(OPEN_W, OPEN_H, D["glass_r"] + D["ring_x"], OPEN_Z)
    yb, yr = -YF, YF + D["recess"]
    bm = bmesh.new()
    weight = bm.edges.layers.float.new("bevel_weight_edge")
    of = [bm.verts.new((x, YF, z)) for x, z in outer]
    ob = [bm.verts.new((x, yb, z)) for x, z in outer]
    rf = [bm.verts.new((x, YF, z)) for x, z in inner]
    rb = [bm.verts.new((x, yr, z)) for x, z in inner]
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((of[i], of[j], rf[j], rf[i]))  # Front, around the opening.
        bm.faces.new((of[i], ob[i], ob[j], of[j]))  # Outer side.
        bm.faces.new((rf[i], rf[j], rb[j], rb[i])).material_index = 1  # Wall of the opening.
    bm.faces.new(ob[::-1])
    bm.faces.new(rb).material_index = 1  # Floor of the opening, behind the glass.
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for loop, w in ((of, 1.0), (ob, 1.0), (rf, 0.5), (rb, 0.3)):
        for i in range(n):
            bm.edges.get((loop[i], loop[(i + 1) % n]))[weight] = w
    o = finish("shell", bm, (M["shell"], M["recess"]))
    bevel(o, D["bevel"], weighted=True)
    return o


def glass():
    """The screen glass: a rounded rectangle that bulges a little toward the viewer, UV 0..1."""
    w, h = D["glass_w"], D["glass_h"]
    outline = rrect(w, h, D["glass_r"], 0.0)
    rings = 12
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    center = bm.verts.new((0, 0, 0))
    loops = [[bm.verts.new((x * k / rings, 0, z * k / rings)) for x, z in outline]
             for k in range(1, rings + 1)]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((center, loops[0][i], loops[0][j]))
        for k in range(rings - 1):
            bm.faces.new((loops[k][i], loops[k + 1][i], loops[k + 1][j], loops[k][j]))
    for v in bm.verts:
        x, z = v.co.x, v.co.z
        v.co.y = -D["bulge"] * max(0.0, 1 - (2 * x / w) ** 2) * max(0.0, 1 - (2 * z / h) ** 2)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.x / w + 0.5, loop.vert.co.z / h + 0.5)
    o = finish("glass", bm, (M["screen"],))
    o.location = (0, YF + D["recess"] / 2, OPEN_Z)
    return o


def box(name, loc, dims, mat, width):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0], v.co.y * dims[1], v.co.z * dims[2]))
    o = finish(name, bm, (mat,))
    o.location = loc
    bevel(o, width, 3)
    return o


def disc(name, loc, radius, depth, mat, width):
    """A cylinder whose axis points along -Y, toward the viewer."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=radius, radius2=radius, depth=depth)
    o = finish(name, bm, (mat,))
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)  # The cone axis, +Z, now points to -Y.
    bevel(o, width, 3)
    return o


def details():
    cz = D["chin"] / 2 + 0.02  # Middle of the chin, a little above the bottom bevel.
    for k in (-1, 0, 1):  # Speaker grille.
        box("slot", (-0.58, YF - 0.004, cz + k * 0.075), (0.46, 0.012, 0.028), M["slot"], 0.012)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.03)
    finish("led", bm, (M["led"],)).location = (0.30, YF - 0.008, cz)
    disc("knob", (0.66, YF - 0.035, cz), 0.105, 0.07, M["knob"], 0.02)
    disc("knob_dot", (0.62, YF - 0.072, cz + 0.045), 0.014, 0.008, M["dot"], 0.003)


shell()
glass()
if D["details"]:
    details()

# ---- Light and world ----
center = Vector((0, 0, BODY_H / 2))
world = bpy.data.worlds.new("world")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.72, 0.75, 0.82, 1)
bg.inputs["Strength"].default_value = 0.3


def area(name, offset, size, energy, color=(1, 1, 1)):
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size, light.color = energy, size, color
    o = bpy.data.objects.new(name, light)
    o.location = center + Vector(offset)
    o.rotation_euler = (center - o.location).to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(o)


area("key", (-4.0, -6.0, 7.0), 5.0, 800, (1.0, 0.98, 0.95))  # Upper left, as in classic icons.
area("fill", (6.0, -5.0, 1.5), 6.0, 280, (0.92, 0.95, 1.0))
area("top", (1.5, 4.0, 8.0), 4.0, 290)

# ---- Camera: orthographic, straight ahead and a little from above ----
look = Vector((0, math.cos(ELEV), -math.sin(ELEV)))
cam_data = bpy.data.cameras.new("camera")
cam_data.type = "ORTHO"
cam_data.clip_start, cam_data.clip_end = 0.1, 100
cam = bpy.data.objects.new("camera", cam_data)
coll.objects.link(cam)
scene.camera = cam
aim = Vector((0, YF + D["recess"] / 2, OPEN_Z)) if PX else center  # Small icons aim at the glass.
cam.location = aim - look * 20
cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
bpy.context.view_layer.update()
right, up = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)), cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
corners = [o.matrix_world @ Vector(c) for o in scene.objects if o.type == "MESH" for c in o.bound_box]
us = [(p - cam.location).dot(right) for p in corners]
vs = [(p - cam.location).dot(up) for p in corners]
if PX:
    # One pixel is P world units. Center the shell, then move it by less than a pixel so that the
    # glass edges fall on pixel edges; a spare pixel goes to the lower right, under the shadow.
    cam_data.ortho_scale = RES * P
    rows = brand.PIXEL[PX]["rows"]
    cu, cv = (min(us) + max(us)) / 2 / P, (min(vs) + max(vs)) / 2 / P
    left, bottom = RES / 2 - GLASS_PX / 2, RES / 2 - rows / 2
    su, sv = math.floor(left - cu) - left, math.ceil(bottom - cv) - bottom
    cam_data.shift_x, cam_data.shift_y = -su / RES, -sv / RES
else:
    cam_data.ortho_scale = max(max(us) - min(us), max(vs) - min(vs)) * 1.02
    cam_data.shift_x = (min(us) + max(us)) / 2 / cam_data.ortho_scale
    cam_data.shift_y = (min(vs) + max(vs)) / 2 / cam_data.ortho_scale


# ---- Render ----
def use_gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
        except TypeError:  # This build does not offer the backend.
            continue
        prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            return kind
    scene.cycles.device = "CPU"
    return "CPU"


scene.render.engine = "CYCLES"
print("DEVICE", use_gpu())
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = not PX
if PX:  # Each pixel averages its own area only, so edges on pixel lines stay sharp.
    scene.cycles.pixel_filter_type = "BOX"
    scene.cycles.filter_width = 1.0
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.render.filepath = OUT
if GUI:  # A view only: no splash screen, no save prompt, the camera view with the render engine.
    view = bpy.context.preferences.view
    view.show_splash = view.use_save_prompt = False  # --factory-startup saves no preferences.
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.shading.type = "RENDERED"
else:
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("RENDER_DONE", OUT)
