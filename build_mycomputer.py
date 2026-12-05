# XP 复古“我的电脑”图标：米色 CRT + 桌面主机 + 蓝天绿丘屏幕，Cycles 渲染透明 PNG
# 用法： blender -b -P build_mycomputer.py -- [输出目录]
import bpy, bmesh, math, os, sys
from mathutils import Vector

OUT = "A:/woslicer-dx/icons"
if "--" in sys.argv:
    rest = sys.argv[sys.argv.index("--") + 1:]
    if rest: OUT = rest[0]
RES = 1024

def lin(c):
    f = lambda v: (v/255.0)/12.92 if v/255.0 <= 0.04045 else (((v/255.0)+0.055)/1.055)**2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)

def set_in(node, names, val):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = val
            return True
    return False

# ---- 清场 ----
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
scene = bpy.context.scene
coll = scene.collection

# ---- 材质 ----
def plastic(name, rgb, rough=0.33, coat=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(rgb)
    b.inputs["Roughness"].default_value = rough
    set_in(b, ["Coat Weight", "Clearcoat"], coat)
    set_in(b, ["Coat Roughness", "Clearcoat Roughness"], 0.08)
    return m

def emissive(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    set_in(b, ["Emission Color", "Emission"], lin(rgb))
    set_in(b, ["Emission Strength"], strength)
    return m

beige  = plastic("beige", (222, 213, 184))
beige2 = plastic("beige_light", (236, 230, 208))
dark   = plastic("dark", (34, 36, 42), 0.4, 0.2)
grey   = plastic("grey", (170, 168, 160), 0.35, 0.2)
led    = emissive("led", (70, 255, 90), 10.0)

screen_mat = bpy.data.materials.new("screen"); screen_mat.use_nodes = True
nt = screen_mat.node_tree
b = nt.nodes["Principled BSDF"]
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(os.path.join(OUT, "bliss_screen.png"))
tex.interpolation = "Cubic"
nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
em_in = "Emission Color" if "Emission Color" in b.inputs else "Emission"
nt.links.new(tex.outputs["Color"], b.inputs[em_in])
set_in(b, ["Emission Strength"], 0.9)
b.inputs["Roughness"].default_value = 0.12
set_in(b, ["Coat Weight", "Clearcoat"], 1.0)
set_in(b, ["Coat Roughness", "Clearcoat Roughness"], 0.03)

# ---- 几何工具 ----
def link(obj, mat=None):
    coll.objects.link(obj)
    if mat: obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def box(name, loc, dims, mat, bevel=0.04, seg=4):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dims[0]; v.co.y *= dims[1]; v.co.z *= dims[2]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc
    link(o, mat)
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"
        md.harden_normals = True
        try: me.use_auto_smooth = True
        except Exception: pass
    return o

def cyl(name, loc, r, h, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=48, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL"); md.width = bevel; md.segments = 3
    return o

def rrect_screen(name, y, w, h, r, mat, uvmap=True):
    """朝 -Y 的圆角矩形面片，UV 铺满 0..1"""
    pts = []
    for cx, cz, a0 in [(w-r, h-r, 0), (-(w-r), h-r, 90), (-(w-r), -(h-r), 180), (w-r, -(h-r), 270)]:
        for i in range(9):
            a = math.radians(a0 + i * 90 / 8)
            pts.append((cx + r*math.cos(a), cz + r*math.sin(a)))
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]
    f = bm.faces.new(vs[::-1])            # 反序使法线朝 -Y
    if f.normal.y > 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    uv = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for l in face.loops:
            l[uv].uv = ((l.vert.co.x + w) / (2*w), (l.vert.co.z + h) / (2*h))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = (0, y, 0)
    coll.objects.link(o); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---- 模型（单位≈米，Z 向上，正面朝 -Y） ----
# 桌面主机
box("case", (0, 0, 0.225), (2.3, 1.6, 0.45), beige, 0.06)
box("case_top_lip", (0, 0, 0.452), (2.24, 1.54, 0.02), beige2, 0.01, 2)
box("cd_bay", (-0.45, -0.805, 0.225), (1.0, 0.03, 0.2), beige2, 0.02)
box("cd_slot", (-0.45, -0.822, 0.255), (0.82, 0.012, 0.018), dark, 0.004, 2)
cyl("cd_btn", (0.0, -0.822, 0.19), 0.025, 0.012, grey, rot=(math.radians(90), 0, 0))
box("fd_bay", (0.55, -0.805, 0.225), (0.5, 0.03, 0.2), beige2, 0.02)
box("fd_slot", (0.55, -0.822, 0.25), (0.34, 0.012, 0.016), dark, 0.004, 2)
box("fd_btn", (0.72, -0.822, 0.17), (0.06, 0.014, 0.02), grey, 0.004, 2)
cyl("pwr_btn", (0.98, -0.815, 0.225), 0.075, 0.03, grey, rot=(math.radians(90), 0, 0), bevel=0.008)
sph = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(0.98, -0.83, 0.33))
o = bpy.context.active_object; o.name = "led_case"; o.data.materials.append(led)
for p in o.data.polygons: p.use_smooth = True
# 显示器底座
cyl("stand", (0, 0.0, 0.5), 0.5, 0.1, beige2, bevel=0.02)
cyl("neck", (0, 0.0, 0.58), 0.28, 0.1, beige, bevel=0.02)
# CRT 外壳：前框 + 渐缩后盖
box("bezel", (0, -0.2, 1.45), (2.0, 0.5, 1.7), beige, 0.09, 5)
box("back_mid", (0, 0.32, 1.5), (1.64, 0.7, 1.4), beige, 0.12, 5)
box("back_end", (0, 0.72, 1.52), (1.2, 0.5, 1.05), beige, 0.14, 5)
# 屏幕：深色内框 + 贴图玻璃
rrect_screen("inner_bezel", -0.4535, 0.88, 0.68, 0.15, dark)
bpy.data.objects["inner_bezel"].data.materials.clear()
bpy.data.objects["inner_bezel"].data.materials.append(dark)
rrect_screen("screen", -0.4565, 0.80, 0.60, 0.11, screen_mat)
for o in bpy.data.objects:
    if o.name in ("inner_bezel", "screen"):
        o.location.z = 1.57
# 前框按钮和灯
cyl("mon_btn", (0.72, -0.46, 0.76), 0.05, 0.03, grey, rot=(math.radians(90), 0, 0), bevel=0.006)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(0.52, -0.462, 0.76))
o = bpy.context.active_object; o.name = "led_mon"; o.data.materials.append(led)
for p in o.data.polygons: p.use_smooth = True
box("mon_vent", (-0.5, -0.462, 0.76), (0.55, 0.01, 0.02), grey, 0.003, 2)

# 阴影接收面（透明背景下的柔和投影）
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0.1, 0))
gp = bpy.context.active_object; gp.name = "ground"
gp.is_shadow_catcher = True

# ---- 灯光 / 世界 ----
world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.80, 0.86, 0.98, 1); bg.inputs[1].default_value = 0.55

target = bpy.data.objects.new("target", None); target.location = (0, 0.1, 1.15); coll.objects.link(target)
def area(name, loc, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.size = size; ld.color = color
    o = bpy.data.objects.new(name, ld); o.location = loc; coll.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = target
    c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o
area("key",  (-4.5, -5.5, 6.5), 5.0, 900, (1.0, 0.97, 0.92))
area("fill", ( 6.5, -4.0, 2.5), 5.0, 260, (0.85, 0.92, 1.0))
area("rim",  ( 2.0,  6.5, 5.0), 4.0, 400, (1.0, 1.0, 1.0))

# ---- 相机（正交，3/4 俯视） ----
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"; cd.ortho_scale = 3.9
cam = bpy.data.objects.new("cam", cd); cam.location = (3.4, -8.0, 4.6); coll.objects.link(cam)
c = cam.constraints.new("TRACK_TO"); c.target = target
c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
scene.camera = cam

# ---- 渲染设置 ----
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = RES; scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
try:
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
except Exception: pass
path = os.path.join(OUT, "mycomputer_render.png")
scene.render.filepath = path
bpy.ops.render.render(write_still=True)
print("RENDER_DONE", path)
