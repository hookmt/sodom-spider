"""
Generator obudowy dla projektu Spider v2.3 (ESP32-S3 Waveshare + PCM5102A) w Blenderze 5.2.
Includes a tighter lid fit based on the earlier prototype.
The intended lead-in chamfer was never implemented.
"""

import bpy
import bmesh
import math
import os

# Reset sceny
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.unit_settings.scale_length = 0.001

# Parametry bryły
WALL = 2.0
FLOOR = 2.0
LID_THICKNESS = 2.0
CLEARANCE_LID = 0.07 # Zmniejszony luz: kołnierz jest o ~0.46 mm szerszy niż w v1, ciasny friction-fit
R_OUTER = 4.5
R_INNER = R_OUTER - WALL # 2.5 mm

INT_X = 68.0
INT_Y = 68.0
INT_Z = 28.0

EXT_X = INT_X + 2 * WALL # 72.0 mm
EXT_Y = INT_Y + 2 * WALL # 72.0 mm
EXT_Z = INT_Z + FLOOR    # 30.0 mm

print(f"Generowanie obudowy Spider v2.3: {EXT_X:.1f} x {EXT_Y:.1f} x {EXT_Z:.1f} mm (pasowanie pokrywy: {CLEARANCE_LID} mm/stronę)")

def make_rounded_rect_mesh(name, width, depth, height, radius, z_offset=0.0, location=(0,0,0)):
    bm = bmesh.new()
    hw = width / 2.0
    hd = depth / 2.0
    r = max(0.2, min(radius, hw - 0.2, hd - 0.2))
    
    corners = [
        (hw - r, hd - r, 0.0),
        (-hw + r, hd - r, math.pi / 2.0),
        (-hw + r, -hd + r, math.pi),
        (hw - r, -hd + r, 1.5 * math.pi)
    ]
    
    verts_bottom = []
    segs = 8
    for cx, cy, start_ang in corners:
        for i in range(segs):
            ang = start_ang + (math.pi / 2.0) * (i / segs)
            vx = cx + r * math.cos(ang)
            vy = cy + r * math.sin(ang)
            v = bm.verts.new((vx, vy, z_offset))
            verts_bottom.append(v)
            
    bm.faces.new(verts_bottom)
    res = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    extruded_verts = [v for v in res['geom'] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, height), verts=extruded_verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj

def apply_bool(target, tool, operation):
    mod = target.modifiers.new(name="BoolOp", type='BOOLEAN')
    mod.operation = operation
    mod.object = tool
    mod.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target
    target.select_set(True)
    bpy.ops.object.modifier_apply(modifier="BoolOp")
    bpy.data.objects.remove(tool, do_unlink=True)

# 1. Główna bryła podstawy
base = make_rounded_rect_mesh("Spider_Base", EXT_X, EXT_Y, EXT_Z, R_OUTER, z_offset=0.0)

# 2. Wybranie wnętrza (kieszeń)
pocket = make_rounded_rect_mesh("Hollow_Pocket", INT_X, INT_Y, INT_Z + 2.0, R_INNER, z_offset=FLOOR)
apply_bool(base, pocket, 'DIFFERENCE')

# 3. Porty na tylnej ściance (-Y = -EXT_Y / 2.0 = -36.0 mm)
rear_wall_y = -EXT_Y / 2.0

# USB-C: środek X = 17.0 mm od lewej zewnętrznej krawędzi (X = -36.0 + 17.0 = -19.0 mm)
# Środek Z = 7.0 mm od spodu
usbc_x = -EXT_X / 2.0 + 17.0
usbc_z = 7.0
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(usbc_x, rear_wall_y, usbc_z))
cut_usbc = bpy.context.active_object
cut_usbc.scale = (14.0, WALL * 4.0, 7.5)
bpy.ops.object.transform_apply(scale=True)
apply_bool(base, cut_usbc, 'DIFFERENCE')

# Jack 3.5 mm: środek X = 7.6 mm od prawej zewnętrznej krawędzi (X = +36.0 - 7.6 = +28.4 mm)
# Środek Z = 11.4 mm od spodu
jack_x = EXT_X / 2.0 - 7.6
jack_z = 11.4
bpy.ops.mesh.primitive_cylinder_add(
    radius=4.25,
    depth=WALL * 4.0,
    location=(jack_x, rear_wall_y, jack_z),
    rotation=(math.radians(90), 0, 0),
    vertices=32
)
cut_jack = bpy.context.active_object
apply_bool(base, cut_jack, 'DIFFERENCE')

# 4. Słupki montażowe i półki dla ESP32-S3 (Waveshare 63.3 x 25.4 mm)
esp_w = 25.4
esp_l = 63.3
esp_rail_h = 4.5

esp_holes = [
    (usbc_x - 10.4, -31.5),
    (usbc_x + 10.4, -31.5),
    (usbc_x - 10.4, 26.9),
    (usbc_x + 10.4, 26.9)
]

for px, py in esp_holes:
    bpy.ops.mesh.primitive_cylinder_add(
        radius=2.5,
        depth=esp_rail_h,
        location=(px, py, FLOOR + esp_rail_h / 2.0),
        vertices=24
    )
    post = bpy.context.active_object
    apply_bool(base, post, 'UNION')

for px, py in esp_holes:
    hole_depth = 4.0
    hole_z = (FLOOR + esp_rail_h) - (hole_depth / 2.0)
    bpy.ops.mesh.primitive_cylinder_add(
        radius=0.9,
        depth=hole_depth,
        location=(px, py, hole_z),
        vertices=16
    )
    hole = bpy.context.active_object
    apply_bool(base, hole, 'DIFFERENCE')

for rx in [usbc_x - (esp_w / 2.0) + 1.0, usbc_x + (esp_w / 2.0) - 1.0]:
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(rx, -INT_Y / 2.0 + esp_l / 2.0, FLOOR + esp_rail_h / 2.0)
    )
    rail = bpy.context.active_object
    rail.scale = (2.2, esp_l - 10.0, esp_rail_h)
    bpy.ops.object.transform_apply(scale=True)
    apply_bool(base, rail, 'UNION')

# 5. Podpory dla płytki DAC PCM5102A (31.8 x 17.5 mm)
dac_l_x = 31.8
dac_w_y = 17.5
dac_center_x = (INT_X / 2.0) - (dac_l_x / 2.0) # +18.1 mm
dac_center_y = (-INT_Y / 2.0) + (dac_w_y / 2.0) # -25.25 mm
dac_rail_h = 5.2

for px, py in [
    ((INT_X / 2.0) - 3.5, (-INT_Y / 2.0) + 3.5),
    ((INT_X / 2.0) - 3.5, (-INT_Y / 2.0) + dac_w_y - 3.0),
    (dac_center_x - (dac_l_x / 2.0) + 3.5, (-INT_Y / 2.0) + 3.5),
    (dac_center_x - (dac_l_x / 2.0) + 3.5, (-INT_Y / 2.0) + dac_w_y - 3.0)
]:
    bpy.ops.mesh.primitive_cube_add(
        size=1.0,
        location=(px, py, FLOOR + dac_rail_h / 2.0)
    )
    dac_post = bpy.context.active_object
    dac_post.scale = (6.0, 5.0, dac_rail_h)
    bpy.ops.object.transform_apply(scale=True)
    apply_bool(base, dac_post, 'UNION')

bpy.ops.mesh.primitive_cube_add(
    size=1.0,
    location=(dac_center_x, (-INT_Y / 2.0) + dac_w_y + 0.8, FLOOR + dac_rail_h + 0.6)
)
dac_stop = bpy.context.active_object
dac_stop.scale = (dac_l_x - 4.0, 1.6, 1.2)
bpy.ops.object.transform_apply(scale=True)
apply_bool(base, dac_stop, 'UNION')

# 6. Szczeliny wentylacyjne w dnie
for sy in [-24, -16, -8, 0, 8, 16, 24]:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(usbc_x, sy, FLOOR / 2.0))
    vent = bpy.context.active_object
    vent.scale = (16.0, 2.0, FLOOR * 2.0)
    bpy.ops.object.transform_apply(scale=True)
    apply_bool(base, vent, 'DIFFERENCE')

# 7. Pokrywa (Lid) drukowana licem na stole (Z = 0)
LID_OFFSET_X = 90.0
lid = make_rounded_rect_mesh("Spider_Lid", EXT_X, EXT_Y, LID_THICKNESS, R_OUTER, z_offset=0.0, location=(LID_OFFSET_X, 0, 0))

# Kołnierz centrujący pokrywy wchodzący do wnętrza obudowy (zwiększony o 0.5 mm)
LIP_H = 2.4
lip_w = INT_X - 2 * CLEARANCE_LID # 68.0 - 0.14 = 67.86 mm
lip_d = INT_Y - 2 * CLEARANCE_LID # 68.0 - 0.14 = 67.86 mm
lip_r = max(0.5, R_INNER - CLEARANCE_LID)
lip = make_rounded_rect_mesh("Lid_Lip", lip_w, lip_d, LIP_H, lip_r, z_offset=LID_THICKNESS, location=(LID_OFFSET_X, 0, 0))
apply_bool(lid, lip, 'UNION')

# Wybranie wnętrza kołnierza
lip_cut = make_rounded_rect_mesh("Lip_Cut", lip_w - 3.2, lip_d - 3.2, LIP_H + 1.0, max(0.2, lip_r - 1.5), z_offset=LID_THICKNESS - 0.5, location=(LID_OFFSET_X, 0, 0))
apply_bool(lid, lip_cut, 'DIFFERENCE')

# The lead-in chamfer was not implemented in the original design.

# Szczeliny wentylacyjne w pokrywie nad ESP32
for sy in [-20, -12, -4, 4, 12, 20]:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(LID_OFFSET_X + usbc_x, sy, LID_THICKNESS / 2.0))
    vent = bpy.context.active_object
    vent.scale = (18.0, 2.0, LID_THICKNESS * 2.5)
    bpy.ops.object.transform_apply(scale=True)
    apply_bool(lid, vent, 'DIFFERENCE')

# 8. Materiały
mat_base = bpy.data.materials.new(name="MatteBlack_Base")
mat_base.diffuse_color = (0.08, 0.08, 0.09, 1.0)
base.data.materials.append(mat_base)

mat_lid = bpy.data.materials.new(name="MatteBlack_Lid")
mat_lid.diffuse_color = (0.12, 0.12, 0.14, 1.0)
lid.data.materials.append(mat_lid)

base.location = (-45.0, 0.0, 0.0)
lid.location = (45.0, 0.0, 0.0)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=True)

# 9. Kamera i oświetlenie
target_empty = bpy.data.objects.new("CamTarget", None)
target_empty.location = (0.0, -5.0, 10.0)
bpy.context.collection.objects.link(target_empty)

cam_data = bpy.data.cameras.new("MainCam")
cam = bpy.data.objects.new("MainCam", cam_data)
cam.location = (0.0, -220.0, 170.0)
bpy.context.collection.objects.link(cam)
scene.camera = cam

tt = cam.constraints.new(type='TRACK_TO')
tt.target = target_empty
tt.track_axis = 'TRACK_NEGATIVE_Z'
tt.up_axis = 'UP_Y'

world = scene.world
if not world:
    world = bpy.data.worlds.new("World")
    scene.world = world
world.use_nodes = True
bg_node = world.node_tree.nodes.get("Background")
if bg_node:
    bg_node.inputs[0].default_value = (0.04, 0.04, 0.05, 1.0)

bpy.ops.object.light_add(type='SUN', location=(0, -80, 150))
sun = bpy.context.active_object
sun.data.energy = 4.0

bpy.ops.object.light_add(type='POINT', location=(-50, -60, 90))
p1 = bpy.context.active_object
p1.data.energy = 160.0

bpy.ops.object.light_add(type='POINT', location=(50, -60, 90))
p2 = bpy.context.active_object
p2.data.energy = 160.0

scene.render.resolution_x = 1280
scene.render.resolution_y = 720

# 10. Eksport plików
out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated")
os.makedirs(out_dir, exist_ok=True)

blend_path = os.path.join(out_dir, "spider_enclosure_v2.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

bpy.ops.object.select_all(action='DESELECT')
base.select_set(True)
bpy.context.view_layer.objects.active = base
stl_base = os.path.join(out_dir, "spider_enclosure_bottom_v2.stl")
bpy.ops.wm.stl_export(filepath=stl_base, export_selected_objects=True)

bpy.ops.object.select_all(action='DESELECT')
lid.select_set(True)
bpy.context.view_layer.objects.active = lid
stl_lid = os.path.join(out_dir, "spider_enclosure_top_v2.stl")
bpy.ops.wm.stl_export(filepath=stl_lid, export_selected_objects=True)

bpy.ops.object.select_all(action='DESELECT')
base.select_set(True)
lid.select_set(True)
stl_set = os.path.join(out_dir, "spider_enclosure_set_v2.stl")
bpy.ops.wm.stl_export(filepath=stl_set, export_selected_objects=True)

render_png = os.path.join(out_dir, "spider_enclosure_render_v2.png")
scene.render.filepath = render_png
bpy.ops.render.render(write_still=True)
print("Generowanie obudowy Spider v2.3 zakonczone sukcesem!")
