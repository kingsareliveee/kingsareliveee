"""
Skyhide 3D Asset Studio — Blender 4.3.2 Headless Renderer
Renders:
  - build_3d/avatar_raw.png   (768x768)  Geometric Skyhide 3D emblem avatar
  - build_3d/hero_raw.png     (1600x540) Floating monolith portal + 4 orbiting repo relics
  - build_3d/echo.png         (720x360)  Echo Shield: tactical acoustic shield + cancellation rings + die
  - build_3d/tricard.png      (720x360)  TRICARD V4: isometric PCB + glowing violet traces + 3D prism
  - build_3d/musicckk.png     (720x360)  Musick: glossy vinyl disc + glass prism + stepped EQ bars
  - build_3d/everything-ai.png(720x360)  Everything AI: 3x3x3 glass neural voxel core + orbiting nodes
  - build_3d/kuber-vault.png  (720x360)  Kuber Vault: armored hex vault cube + glowing dial + metric bars
  - build_3d/elex-vault.png   (720x360)  ELEX Vault: fanned crystal paper slabs + electronics wafer
  - build_3d/meetwithtripathi.png(720x360) MeetwithTripathi: twin glass lenses + P2P cyan light helix
  - build_3d/jmvtc-bill.png   (720x360)  JMVTC Bill: titanium invoice slab + teal bars + route prism
  - build_3d/java.png         (720x360)  30 Days of Java: stepped 30-block tower + warm amber OOP cube

Usage:
  blender --background --python scripts/render_3d_assets.py [-- --only hero,echo]
"""

import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "build_3d")
os.makedirs(OUT_DIR, exist_ok=True)


def parse_only():
    if "--" not in sys.argv:
        return None
    extra = sys.argv[sys.argv.index("--") + 1 :]
    for i, a in enumerate(extra):
        if a == "--only" and i + 1 < len(extra):
            return set(x.strip() for x in extra[i + 1].split(",") if x.strip())
    return None


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_render(width, height, samples=40, bg_color=(0.014, 0.020, 0.036, 1.0)):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False

    eevee = scene.eevee
    eevee.taa_render_samples = samples
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = True
    if hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True

    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - High Contrast", "None"):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    scene.view_settings.exposure = 0.15

    # Dark studio world (deep navy-obsidian, not pure black void)
    world = bpy.data.worlds.new("SkyhideWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = bg_color
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Refined Glare compositor — crisp neon halo without blowing faces white
    scene.use_nodes = True
    ct = scene.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new("CompositorNodeRLayers")
    glare = ct.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 1.05
    glare.size = 7
    glare.mix = -0.55
    comp = ct.nodes.new("CompositorNodeComposite")
    ct.links.new(rl.outputs["Image"], glare.inputs["Image"])
    ct.links.new(glare.outputs["Image"], comp.inputs["Image"])


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    def srgb_to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [srgb_to_lin(int(h[i:i+2], 16) / 255.0) for i in (0, 2, 4)]
    return (r, g, b, alpha)


def make_mat(name, color="#141824", metallic=0.2, roughness=0.28, emission=None,
             emission_strength=0.0, transmission=0.0, coat=0.0, ior=1.45, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_to_rgba(color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = hex_to_rgba(emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0 or transmission > 0:
        if hasattr(mat, "blend_method"):
            try:
                mat.blend_method = "BLEND"
            except Exception:
                pass
    return mat


def make_metal_obsidian(name="Obsidian", color="#1E263B", roughness=0.22):
    return make_mat(name, color=color, metallic=0.84, roughness=roughness, coat=0.65)


def make_glass(name="Glass", color="#8BB8FF", roughness=0.08, alpha=0.45, emission=None, e_str=0.0):
    return make_mat(name, color=color, metallic=0.05, roughness=roughness,
                    transmission=0.80, coat=0.65, ior=1.52, alpha=alpha,
                    emission=emission, emission_strength=e_str)


def make_glow(name, color="#22D3EE", strength=2.6):
    # Clamp rich neon emission so AgX preserves saturated hue instead of clipping pure white
    capped = min(strength, 3.2) if strength > 3.2 else strength
    return make_mat(name, color=color, metallic=0.08, roughness=0.18,
                    emission=color, emission_strength=capped)


def add_bevel(obj, width=0.03, segments=3):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(28)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()


def add_box(name, size=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.035, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (size[0], size[1], size[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, bevel, seg)
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_cyl(name, r=0.5, d=0.2, loc=(0, 0, 0), rot=(0, 0, 0), verts=48, mat=None, bevel=0.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    else:
        bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_torus(name, major=1.0, minor=0.06, loc=(0, 0, 0), rot=(0, 0, 0), major_seg=64, minor_seg=18, mat=None):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor,
        major_segments=major_seg, minor_segments=minor_seg,
        location=loc, rotation=rot,
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_sphere(name, r=0.3, loc=(0, 0, 0), mat=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_curve_tube(name, points, radius=0.03, mat=None):
    curve_data = bpy.data.curves.new(name + "_curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 6
    spline = curve_data.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for idx, p in enumerate(points):
        spline.points[idx].co = (p[0], p[1], p[2], 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_camera(loc, target=(0, 0, 0), lens=50.0):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 100.0
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam
    return cam


def add_area_light(name, loc, target=(0, 0, 0), energy=120, color="#FFFFFF", size=3.0):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lt = bpy.context.active_object
    lt.name = name
    lt.data.energy = energy
    lt.data.color = hex_to_rgba(color)[:3]
    lt.data.size = size
    direction = Vector(target) - Vector(loc)
    lt.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lt


def add_floor(z=-0.95, size=28.0, color="#070A12", roughness=0.22):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    fl = bpy.context.active_object
    fl.name = "StudioFloor"
    fl.data.materials.append(make_mat("FloorMat", color=color, metallic=0.65, roughness=roughness, coat=0.3))
    return fl


def add_studio_lights(accent1="#B78AFF", accent2="#22D3EE", key_e=240, rim_e=260, fill_e=180, target=(0, 0, 0.2)):
    add_area_light("KeyLight", (2.6, -5.2, 4.6), target, energy=key_e, color="#E2ECFF", size=4.6)
    add_area_light("FrontFill", (-2.6, -4.6, 1.8), target, energy=fill_e * 0.65, color="#A5B4FC", size=3.6)
    add_area_light("RimLeft", (-4.4, 2.8, 3.2), target, energy=rim_e, color=accent1, size=3.2)
    add_area_light("RimRight", (5.2, 2.6, 2.4), target, energy=fill_e, color=accent2, size=3.0)
    add_area_light("BottomBounce", (target[0], -2.2, -0.5), target, energy=45, color=accent1, size=3.8)


def add_extruded_poly(name, pts_2d, depth=0.18, loc=(0, 0, 0), mat=None, bevel=0.025):
    """Creates a clean beveled 3D prism facing -Y from 2D (x, z) vertices."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    verts = [bm.verts.new((x, 0.0, z)) for (x, z) in pts_2d]
    face = bm.faces.new(verts)
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    ext_verts = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=ext_verts, vec=(0.0, depth, 0.0))
    bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0.0, -depth / 2.0, 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    bpy.context.collection.objects.link(obj)
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    if mat:
        obj.data.materials.append(mat)
    return obj


def build_skyhide_emblem(center=(0, 0, 0), scale=1.0, m_dark=None, m_violet=None, m_cyan=None):
    """Builds a precision sculpted Skyhide brand emblem: beveled obsidian hex + crisp twin geometric S-blades."""
    cx, cy, cz = center
    objs = []
    # Outer dark beveled hex shield
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=1.52 * scale, depth=0.22 * scale,
                                        location=(cx, cy, cz), rotation=(math.radians(90), 0, math.radians(30)))
    hex_out = bpy.context.active_object
    hex_out.name = "EmblemHex"
    add_bevel(hex_out, 0.05 * scale, 3)
    hex_out.data.materials.append(m_dark)
    objs.append(hex_out)

    # Inner recessed plate highlight rim
    hex_ring = add_torus("EmblemGlowRing", major=1.30 * scale, minor=0.044 * scale,
                         loc=(cx, cy - 0.12 * scale, cz),
                         rot=(math.radians(90), 0, math.radians(30)),
                         major_seg=6, minor_seg=16, mat=m_violet)
    objs.append(hex_ring)

    # Razor-sharp custom extruded geometric twin-blade "S" (sky horizon + peak!)
    upper_s = [
        (-0.56 * scale, 0.16 * scale),
        (-0.14 * scale, 0.72 * scale),
        (0.66 * scale, 0.72 * scale),
        (0.46 * scale, 0.44 * scale),
        (-0.04 * scale, 0.44 * scale),
        (-0.26 * scale, 0.16 * scale),
    ]
    lower_s = [
        (0.56 * scale, -0.16 * scale),
        (0.14 * scale, -0.72 * scale),
        (-0.66 * scale, -0.72 * scale),
        (-0.46 * scale, -0.44 * scale),
        (0.04 * scale, -0.44 * scale),
        (0.26 * scale, -0.16 * scale),
    ]
    u_blade = add_extruded_poly("BladeUpper", upper_s, depth=0.14 * scale,
                                loc=(cx, cy - 0.17 * scale, cz), mat=m_cyan, bevel=0.02 * scale)
    l_blade = add_extruded_poly("BladeLower", lower_s, depth=0.14 * scale,
                                loc=(cx, cy - 0.17 * scale, cz), mat=m_violet, bevel=0.02 * scale)

    # Center floating diamond prism
    core = add_extruded_poly("SkyhideCore",
                             [(0, 0.24 * scale), (0.24 * scale, 0), (0, -0.24 * scale), (-0.24 * scale, 0)],
                             depth=0.22 * scale, loc=(cx, cy - 0.20 * scale, cz), mat=m_dark, bevel=0.025 * scale)
    core_rim = add_torus("CoreRim", major=0.18 * scale, minor=0.022 * scale,
                         loc=(cx, cy - 0.30 * scale, cz), rot=(math.radians(90), 0, 0),
                         major_seg=4, minor_seg=12, mat=m_cyan)
    objs.extend([u_blade, l_blade, core, core_rim])
    return objs


def render_to(filename):
    path = os.path.join(OUT_DIR, filename)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f"[SAVED] {path}")


def render_avatar():
    clear_scene()
    configure_render(768, 768, samples=48, bg_color=(0.012, 0.016, 0.034, 1.0))
    m_dark = make_metal_obsidian("AvDark", "#1D263E", roughness=0.18)
    m_violet = make_glow("AvViolet", "#A855F7", strength=2.6)
    m_cyan = make_glow("AvCyan", "#06B6D4", strength=2.6)

    # Subtle tilted backdrop rings
    add_torus("OrbitOuter", major=2.12, minor=0.025, loc=(0, 0.22, 0),
              rot=(math.radians(72), math.radians(-16), 0), mat=m_cyan)
    add_torus("OrbitInner", major=1.80, minor=0.020, loc=(0, 0.24, 0),
              rot=(math.radians(104), math.radians(22), 0), mat=m_violet)

    build_skyhide_emblem(center=(0, 0, 0), scale=0.98, m_dark=m_dark, m_violet=m_violet, m_cyan=m_cyan)

    # 3 tiny orbiting nodes
    add_sphere("Node1", 0.085, loc=(1.92, -0.25, 0.68), mat=m_cyan)
    add_sphere("Node2", 0.075, loc=(-1.70, -0.22, -0.82), mat=m_violet)
    add_sphere("Node3", 0.06, loc=(-0.92, 0.15, 1.56), mat=m_cyan)

    add_studio_lights("#B78AFF", "#22D3EE", key_e=320, rim_e=320, fill_e=220, target=(0, 0, 0))
    add_camera((0.0, -6.45, 0.25), target=(0, 0, 0), lens=50)
    render_to("avatar_raw.png")


def render_hero():
    clear_scene()
    configure_render(1600, 540, samples=48, bg_color=(0.010, 0.015, 0.030, 1.0))
    m_dark = make_metal_obsidian("HeroDark", "#1A2236", roughness=0.20)
    m_slate = make_mat("HeroSlate", "#202A45", metallic=0.68, roughness=0.26, coat=0.45)
    m_violet = make_glow("HeroViolet", "#A855F7", strength=2.6)
    m_cyan = make_glow("HeroCyan", "#06B6D4", strength=2.7)
    m_indigo = make_glow("HeroIndigo", "#6366F1", strength=2.1)
    m_amber = make_glow("HeroAmber", "#F59E0B", strength=2.3)
    m_emerald = make_glow("HeroEmerald", "#10B981", strength=2.3)
    m_glass = make_glass("HeroGlass", "#8BA8FF", roughness=0.06, alpha=0.40, emission="#6366F1", e_str=0.45)

    add_floor(z=-1.18, size=40.0, color="#0A0E1B", roughness=0.18)

    # Subtle glowing horizon grid rails on the floor
    for i in range(-6, 7):
        add_box(f"GridX_{i}", (22.0, 0.014, 0.008), loc=(0, i * 0.95, -1.172), mat=m_indigo if i % 3 == 0 else m_slate, bevel=0)
    for j in range(-10, 11):
        add_box(f"GridY_{j}", (0.014, 14.0, 0.008), loc=(j * 0.95, 0, -1.172), mat=m_indigo if j % 3 == 0 else m_slate, bevel=0)

    # Right-of-center sculpted monolith portal (leaves generous left breathing room for SKYHIDE wordmark)
    px = 2.95
    add_cyl("HeroDais1", r=1.88, d=0.16, loc=(px, 0.35, -1.08), verts=64, mat=m_dark, bevel=0.03)
    add_torus("HeroDaisGlow", major=1.86, minor=0.022, loc=(px, 0.35, -0.99), mat=m_cyan)
    add_cyl("HeroDais2", r=1.28, d=0.18, loc=(px, 0.35, -0.90), verts=64, mat=m_slate, bevel=0.03)

    # Monumental concentric portal rings (sized cleanly inside hero height!)
    add_torus("PortalOuter", major=1.68, minor=0.055, loc=(px, 0.55, 0.62),
              rot=(math.radians(88), math.radians(10), math.radians(-16)), mat=m_dark)
    add_torus("PortalGlowA", major=1.56, minor=0.026, loc=(px, 0.52, 0.62),
              rot=(math.radians(88), math.radians(10), math.radians(-16)), mat=m_violet)
    add_torus("PortalGlowB", major=1.98, minor=0.020, loc=(px, 0.62, 0.62),
              rot=(math.radians(74), math.radians(-18), math.radians(12)), mat=m_cyan)

    # Central hovering Skyhide emblem inside the portal
    objs = build_skyhide_emblem(center=(px, 0.36, 0.62), scale=0.72, m_dark=m_dark, m_violet=m_violet, m_cyan=m_cyan)
    for o in objs:
        o.rotation_euler.z += math.radians(-16)

    # 4 floating domain relics orbiting cleanly around the portal
    for ix in (-1, 0, 1):
        for iz in (-1, 0, 1):
            add_box(f"RelicAI_{ix}_{iz}", (0.14, 0.14, 0.14),
                    loc=(px + 2.45 + ix * 0.19, 0.15, 1.32 + iz * 0.19),
                    rot=(math.radians(18), math.radians(24), math.radians(12)),
                    mat=m_violet if (ix + iz) % 2 == 0 else m_glass, bevel=0.02, seg=2)
    add_torus("RelicEcho1", major=0.40, minor=0.03, loc=(px - 2.25, -0.05, 1.28),
              rot=(math.radians(70), math.radians(25), 0), mat=m_cyan)
    add_torus("RelicEcho2", major=0.22, minor=0.022, loc=(px - 2.25, -0.05, 1.28),
              rot=(math.radians(70), math.radians(25), 0), mat=m_indigo)
    add_sphere("RelicEchoCore", 0.11, loc=(px - 2.25, -0.05, 1.28), mat=m_cyan)

    add_cyl("RelicVault", r=0.34, d=0.26, loc=(px - 2.02, -0.65, -0.32),
            rot=(math.radians(22), math.radians(-18), math.radians(20)), verts=6, mat=m_dark, bevel=0.03)
    add_torus("RelicVaultGlow", major=0.36, minor=0.020, loc=(px - 2.02, -0.68, -0.32),
              rot=(math.radians(22), math.radians(-18), math.radians(20)), major_seg=6, mat=m_emerald)

    add_cyl("RelicVinyl", r=0.42, d=0.05, loc=(px + 2.35, -0.65, -0.22),
            rot=(math.radians(52), math.radians(-22), math.radians(15)), verts=48, mat=m_dark, bevel=0.01)
    add_torus("RelicVinylRing", major=0.25, minor=0.018, loc=(px + 2.35, -0.65, -0.22),
              rot=(math.radians(52), math.radians(-22), math.radians(15)), mat=m_amber)

    stars = [(-4.8, 3.0, 2.0, 0.045, m_cyan), (-3.2, 3.5, 1.5, 0.035, m_violet),
             (-1.4, 3.2, 2.2, 0.04, m_cyan), (0.1, 3.8, 2.0, 0.05, m_violet),
             (5.8, 2.6, 2.1, 0.045, m_cyan), (-2.1, 2.5, 0.4, 0.03, m_indigo)]
    for idx, (sx, sy, sz, sr, sm) in enumerate(stars):
        add_sphere(f"Star_{idx}", sr, loc=(sx, sy, sz), mat=sm, seg=16)

    add_area_light("HeroKey", (0.5, -5.8, 4.4), (px, 0.3, 0.4), energy=360, color="#DCEBFF", size=4.6)
    add_area_light("HeroFrontFill", (px - 2.8, -5.0, 1.4), (px, 0.3, 0.4), energy=150, color="#C4B5FD", size=3.4)
    add_area_light("HeroRimV", (-1.5, 3.4, 3.0), (px, 0.3, 0.4), energy=380, color="#B78AFF", size=3.4)
    add_area_light("HeroRimC", (6.8, 2.2, 2.4), (px, 0.3, 0.4), energy=320, color="#22D3EE", size=3.2)
    add_area_light("HeroFloorFill", (px, -2.6, -0.2), (px, 0.3, 0.3), energy=95, color="#6366F1", size=3.6)

    add_camera((-0.35, -10.2, 1.12), target=(0.48, 0.4, 0.36), lens=34)
    render_to("hero_raw.png")


def card_stage(accent1="#B78AFF", accent2="#22D3EE"):
    clear_scene()
    configure_render(720, 360, samples=40, bg_color=(0.012, 0.017, 0.032, 1.0))
    add_floor(z=-0.95, size=26.0, color="#0B0F1D", roughness=0.22)
    add_studio_lights(accent1, accent2, key_e=260, rim_e=280, fill_e=210, target=(1.25, 0.0, 0.12))
    add_camera((-0.55, -6.55, 2.55), target=(0.10, 0.0, 0.08), lens=40)


def render_echo():
    """Echo Shield: Tactical acoustic shield + concentric ANC cancellation rings + dual compute die."""
    card_stage("#22D3EE", "#3B82F6")
    ox = 1.15
    m_dark = make_metal_obsidian("E_Dark", "#121826", 0.20)
    m_steel = make_mat("E_Steel", "#27334B", metallic=0.88, roughness=0.26, coat=0.4)
    m_cyan = make_glow("E_Cyan", "#22D3EE", 7.0)
    m_blue = make_glow("E_Blue", "#3B82F6", 5.5)
    m_glass = make_glass("E_Glass", "#38BDF8", 0.08, 0.42, "#0EA5E9", 0.8)

    # Pedestal
    add_cyl("EchoBase", r=1.18, d=0.14, loc=(ox, 0, -0.86), verts=6, mat=m_dark, bevel=0.025)
    add_torus("EchoBaseGlow", major=1.18, minor=0.018, loc=(ox, 0, -0.78), major_seg=6, mat=m_cyan)

    # Sculpted hexagonal tactical shield core
    add_cyl("ShieldBody", r=0.82, d=0.20, loc=(ox, 0.0, 0.22),
            rot=(math.radians(74), math.radians(-16), math.radians(14)), verts=6, mat=m_steel, bevel=0.04)
    add_cyl("ShieldCore", r=0.42, d=0.26, loc=(ox - 0.04, -0.06, 0.22),
            rot=(math.radians(74), math.radians(-16), math.radians(14)), verts=6, mat=m_dark, bevel=0.03)
    add_torus("ShieldRim", major=0.72, minor=0.032, loc=(ox - 0.04, -0.10, 0.22),
              rot=(math.radians(74), math.radians(-16), math.radians(14)), major_seg=6, mat=m_cyan)

    # Concentric acoustic wave cancellation rings radiating forward
    for i, (rad, yoff, mat) in enumerate([(0.34, -0.35, m_cyan), (0.62, -0.58, m_blue), (0.92, -0.82, m_glass)]):
        add_torus(f"WaveRing_{i}", major=rad, minor=0.022 if i < 2 else 0.018,
                  loc=(ox - 0.10 * (i + 1), yoff, 0.24 - 0.03 * i),
                  rot=(math.radians(74), math.radians(-16), math.radians(14)), mat=mat)

    # Floating sine-waveform equalizer pins flanking the shield
    for k in range(9):
        t = (k - 4) * 0.22
        h = 0.28 + 0.52 * abs(math.sin(k * 0.85))
        add_box(f"EchoBar_{k}", (0.065, 0.065, h),
                loc=(ox + t * 0.92, 0.55, -0.35 + h / 2), mat=m_blue if k % 2 else m_cyan, bevel=0.012)

    render_to("echo.png")


def render_tricard():
    """TRICARD V4: Isometric dark PCB board + glowing violet traces + IC die + floating 3D wireframe prism."""
    card_stage("#B78AFF", "#22D3EE")
    ox = 1.15
    m_pcb = make_metal_obsidian("T_PCB", "#0E111B", 0.26)
    m_ic = make_mat("T_IC", "#181C2B", metallic=0.82, roughness=0.22, coat=0.6)
    m_violet = make_glow("T_Violet", "#B78AFF", 7.2)
    m_cyan = make_glow("T_Cyan", "#22D3EE", 5.8)
    m_gold = make_mat("T_Gold", "#E8B94E", metallic=0.95, roughness=0.22)
    m_glass = make_glass("T_Glass", "#B78AFF", 0.05, 0.35, "#8B5CF6", 0.7)

    # Tilted PCB slab
    board = add_box("PCB", (2.35, 1.75, 0.14), loc=(ox, 0.0, -0.45),
                    rot=(math.radians(8), math.radians(-6), math.radians(26)), mat=m_pcb, bevel=0.025)
    # Glowing violet border trace
    add_box("PCBTrim", (2.40, 1.80, 0.025), loc=(ox, 0.0, -0.45),
            rot=(math.radians(8), math.radians(-6), math.radians(26)), mat=m_violet, bevel=0.008)
    # Main central IC chip
    add_box("ICBody", (0.72, 0.72, 0.16), loc=(ox - 0.05, 0.02, -0.26),
            rot=(math.radians(8), math.radians(-6), math.radians(26)), mat=m_ic, bevel=0.025)
    add_box("ICCoreGlow", (0.34, 0.34, 0.04), loc=(ox - 0.05, 0.02, -0.17),
            rot=(math.radians(8), math.radians(-6), math.radians(26)), mat=m_violet, bevel=0.008)
    # Gold pins around chip
    for s in (-0.42, 0.42):
        for p in (-0.24, -0.08, 0.08, 0.24):
            ang = math.radians(26)
            dx = p * math.cos(ang) - s * math.sin(ang)
            dy = p * math.sin(ang) + s * math.cos(ang)
            add_box(f"Pin_{s}_{p}", (0.05, 0.10, 0.04), loc=(ox - 0.05 + dx, 0.02 + dy, -0.34),
                    rot=(math.radians(8), math.radians(-6), ang), mat=m_gold, bevel=0.005)

    # Capacitors & glowing component towers
    add_cyl("Cap1", r=0.14, d=0.34, loc=(ox + 0.72, 0.18, -0.18), mat=m_ic, bevel=0.02)
    add_torus("Cap1Glow", major=0.145, minor=0.015, loc=(ox + 0.72, 0.18, -0.04), mat=m_cyan)
    add_cyl("Cap2", r=0.11, d=0.26, loc=(ox + 0.45, -0.52, -0.22), mat=m_ic, bevel=0.018)
    add_torus("Cap2Glow", major=0.115, minor=0.014, loc=(ox + 0.45, -0.52, -0.11), mat=m_violet)

    # Floating glowing circuit trace tubes leading up into a 3D wireframe octahedron prism (3D viewport!)
    trace_pts = [
        [(ox - 0.85, -0.2, -0.36), (ox - 0.42, -0.08, -0.36)],
        [(ox - 0.80, 0.35, -0.36), (ox - 0.38, 0.18, -0.36)],
        [(ox + 0.25, 0.62, -0.36), (ox + 0.12, 0.28, -0.36)],
    ]
    for idx, pts in enumerate(trace_pts):
        add_curve_tube(f"Trace_{idx}", pts, radius=0.022, mat=m_cyan if idx % 2 else m_violet)

    # Floating holographic glass cube (3D viewport symbol)
    bpy.ops.mesh.primitive_cube_add(size=0.66, location=(ox - 0.05, 0.02, 0.56),
                                    rotation=(math.radians(32), math.radians(24), math.radians(42)))
    holo = bpy.context.active_object
    holo.data.materials.append(m_glass)
    add_bevel(holo, 0.03, 2)
    # Wireframe glow cage around it
    bpy.ops.mesh.primitive_cube_add(size=0.72, location=(ox - 0.05, 0.02, 0.56),
                                    rotation=(math.radians(32), math.radians(24), math.radians(42)))
    cage = bpy.context.active_object
    wm = cage.modifiers.new("Wire", "WIREFRAME")
    wm.thickness = 0.024
    cage.data.materials.append(m_violet)

    render_to("tricard.png")


def render_musicckk():
    """Musick: Levitating glossy vinyl disc + neon rose/cyan prism ring + visible 3D equalizer bars."""
    card_stage("#F472B6", "#22D3EE")
    ox = 1.25
    m_vinyl = make_mat("M_Vinyl", "#161B29", metallic=0.72, roughness=0.14, coat=0.95)
    m_pink = make_glow("M_Pink", "#EC4899", 2.5)
    m_cyan = make_glow("M_Cyan", "#06B6D4", 2.4)
    m_violet = make_glow("M_Violet", "#A855F7", 2.2)

    # Floating angled vinyl shifted left-of-center of the stage so EQ towers gleam beside it
    v_rot = (math.radians(58), math.radians(-22), math.radians(24))
    add_cyl("Vinyl", r=0.80, d=0.07, loc=(ox - 0.36, -0.10, 0.06), rot=v_rot, verts=72, mat=m_vinyl, bevel=0.015)
    add_torus("Groove1", major=0.64, minor=0.016, loc=(ox - 0.37, -0.14, 0.06), rot=v_rot, mat=m_cyan)
    add_torus("Groove2", major=0.46, minor=0.014, loc=(ox - 0.38, -0.15, 0.06), rot=v_rot, mat=m_pink)
    add_cyl("Label", r=0.25, d=0.09, loc=(ox - 0.38, -0.14, 0.06), rot=v_rot, verts=48, mat=m_pink, bevel=0.012)
    add_cyl("Spindle", r=0.06, d=0.13, loc=(ox - 0.39, -0.15, 0.06), rot=v_rot, verts=24, mat=m_vinyl, bevel=0.01)

    # Prominent stepped 3D equalizer towers on right side
    heights = [0.45, 0.92, 1.38, 1.05, 1.62, 0.78, 1.18]
    mats = [m_cyan, m_violet, m_pink, m_cyan, m_pink, m_violet, m_cyan]
    for i, (h, mt) in enumerate(zip(heights, mats)):
        add_box(f"EQ_{i}", (0.14, 0.14, h), loc=(ox + 0.16 + i * 0.21, 0.56 - i * 0.06, -0.90 + h / 2), mat=mt, bevel=0.022)

    add_torus("AudioOrbit", major=1.02, minor=0.020, loc=(ox - 0.30, -0.02, 0.06),
              rot=(math.radians(78), math.radians(16), math.radians(-14)), mat=m_violet)
    render_to("musicckk.png")


def render_everything_ai():
    """Everything AI: 3x3x3 glowing glass neural/skills cube with orbiting plugin satellites."""
    card_stage("#A78BFA", "#22D3EE")
    ox = 1.15
    m_dark = make_metal_obsidian("AI_Dark", "#121728", 0.18)
    m_violet = make_glow("AI_Violet", "#B78AFF", 6.5)
    m_cyan = make_glow("AI_Cyan", "#22D3EE", 6.2)
    m_glass = make_glass("AI_Glass", "#818CF8", 0.06, 0.42, "#6366F1", 0.85)

    # Rotate parent Empty for crisp isometric cluster angle
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(ox, 0.0, 0.15))
    parent = bpy.context.active_object
    parent.rotation_euler = (math.radians(24), math.radians(-22), math.radians(38))

    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            for iz in (-1, 0, 1):
                if abs(ix) == 1 and abs(iy) == 1 and abs(iz) == 1:
                    mat = m_cyan
                elif (ix == 0 and iy == 0 and iz == 0):
                    mat = m_violet
                elif (ix + iy + iz) % 2 == 0:
                    mat = m_dark
                else:
                    mat = m_glass
                c = add_box(f"Vox_{ix}_{iy}_{iz}", (0.29, 0.29, 0.29),
                            loc=(ix * 0.37, iy * 0.37, iz * 0.37), mat=mat, bevel=0.04, seg=3)
                c.parent = parent

    # Outer orbital skill rings & satellite spheres
    add_torus("AIRing1", major=1.32, minor=0.02, loc=(ox, 0, 0.15),
              rot=(math.radians(74), math.radians(26), 0), mat=m_cyan)
    add_torus("AIRing2", major=1.18, minor=0.018, loc=(ox, 0, 0.15),
              rot=(math.radians(108), math.radians(-30), math.radians(12)), mat=m_violet)
    for k, (sx, sy, sz, sm) in enumerate([
        (ox + 1.24, -0.35, 0.58, m_cyan),
        (ox - 1.15, -0.40, -0.22, m_violet),
        (ox + 0.35, -0.95, 0.92, m_cyan),
    ]):
        add_sphere(f"Sat_{k}", 0.11, loc=(sx, sy, sz), mat=sm)

    render_to("everything-ai.png")


def render_kuber_vault():
    """Kuber Vault: Armored hex obsidian vault cube + glowing emerald dial + rising analytics bars."""
    card_stage("#10B981", "#22D3EE")
    ox = 1.15
    m_dark = make_metal_obsidian("KV_Dark", "#0F171A", 0.18)
    m_steel = make_mat("KV_Steel", "#233438", metallic=0.88, roughness=0.25, coat=0.5)
    m_em = make_glow("KV_Emerald", "#10B981", 6.5)
    m_mint = make_glow("KV_Mint", "#34D399", 5.2)
    m_gold = make_mat("KV_Gold", "#F59E0B", metallic=0.92, roughness=0.20)

    # Vault chassis
    vrot = (math.radians(10), math.radians(-6), math.radians(-26))
    add_box("VaultBody", (1.32, 1.05, 1.32), loc=(ox - 0.12, 0.08, 0.04), rot=vrot, mat=m_dark, bevel=0.08, seg=4)
    # Armored front door panel
    add_box("VaultDoor", (1.02, 0.14, 1.02), loc=(ox - 0.34, -0.44, 0.04), rot=vrot, mat=m_steel, bevel=0.04, seg=3)
    # Concentric glowing vault dial
    add_torus("VaultGlowRing", major=0.34, minor=0.028, loc=(ox - 0.38, -0.52, 0.04),
              rot=(math.radians(90), math.radians(-6), math.radians(-26)), mat=m_em)
    add_cyl("VaultDial", r=0.22, d=0.14, loc=(ox - 0.39, -0.55, 0.04),
            rot=(math.radians(90), math.radians(-6), math.radians(-26)), verts=32, mat=m_gold, bevel=0.02)
    # Spoke handles on dial
    for a in (0, 60, 120):
        add_box(f"DialSpoke_{a}", (0.38, 0.05, 0.05), loc=(ox - 0.42, -0.60, 0.04),
                rot=(0, math.radians(a), math.radians(-26)), mat=m_em, bevel=0.01)

    # Rising analytics bars beside the vault
    for idx, h in enumerate([0.36, 0.62, 0.92, 1.30]):
        add_box(f"KVBar_{idx}", (0.18, 0.18, h),
                loc=(ox + 0.72 + idx * 0.24, -0.15 + idx * 0.08, -0.92 + h / 2),
                rot=(0, 0, math.radians(-20)), mat=m_mint if idx == 3 else m_em, bevel=0.025)

    render_to("kuber-vault.png")


def render_elex_vault():
    """ELEX Vault: Fanned translucent glowing academic glass slabs + semiconductor silicon wafer."""
    card_stage("#38BDF8", "#6366F1")
    ox = 1.15
    m_dark = make_metal_obsidian("EL_Dark", "#0F1526", 0.20)
    m_sky = make_glow("EL_Sky", "#38BDF8", 6.2)
    m_ind = make_glow("EL_Indigo", "#818CF8", 5.6)
    m_glass = make_glass("EL_Glass", "#60A5FA", 0.06, 0.46, "#3B82F6", 0.85)

    # Base pedestal disc (silicon wafer aesthetic)
    add_cyl("Wafer", r=1.08, d=0.12, loc=(ox, 0.05, -0.84), verts=48, mat=m_dark, bevel=0.02)
    add_torus("WaferRing", major=1.06, minor=0.02, loc=(ox, 0.05, -0.77), mat=m_sky)

    # 5 fanned floating glass document slabs
    for i in range(5):
        z = -0.32 + i * 0.25
        y = 0.22 - i * 0.11
        x = ox - 0.18 + i * 0.11
        r_z = math.radians(-28 + i * 11)
        mat = m_glass if i < 4 else m_dark
        add_box(f"Paper_{i}", (1.35, 0.96, 0.075), loc=(x, y, z),
                rot=(math.radians(10), math.radians(-8), r_z), mat=mat, bevel=0.02)
        add_box(f"PaperEdge_{i}", (0.85, 0.08, 0.085), loc=(x, y - 0.28, z + 0.01),
                rot=(math.radians(10), math.radians(-8), r_z),
                mat=m_sky if i % 2 == 0 else m_ind, bevel=0.012)

    # Floating semiconductor crystal diamond above stack
    add_box("ElexChip", (0.42, 0.42, 0.12), loc=(ox + 0.25, -0.15, 0.95),
            rot=(math.radians(26), math.radians(22), math.radians(45)), mat=m_sky, bevel=0.02)

    render_to("elex-vault.png")


def render_meetwithtripathi():
    """MeetwithTripathi: Twin facing glossy WebRTC glass camera lenses linked by cyan P2P helix."""
    card_stage("#22D3EE", "#A78AFF")
    ox = 1.15
    m_dark = make_metal_obsidian("MW_Dark", "#121524", 0.16)
    m_cyan = make_glow("MW_Cyan", "#22D3EE", 7.0)
    m_violet = make_glow("MW_Violet", "#A78BFA", 6.5)
    m_glass = make_glass("MW_Glass", "#67E8F9", 0.04, 0.50, "#06B6D4", 1.1)

    for side, (lx, glow_mat, yaw) in enumerate([(-0.88, m_cyan, 20), (0.88, m_violet, -20)]):
        px = ox + lx
        rot = (math.radians(90), 0, math.radians(yaw + (90 if side == 0 else -90)))
        add_cyl(f"CamBody_{side}", r=0.46, d=0.44, loc=(px, 0.0, 0.16), rot=rot, verts=48, mat=m_dark, bevel=0.04)
        add_torus(f"CamRing_{side}", major=0.42, minor=0.032, loc=(px + (0.20 if side == 0 else -0.20), -0.06, 0.16),
                  rot=rot, mat=glow_mat)
        add_sphere(f"CamLens_{side}", 0.24, loc=(px + (0.18 if side == 0 else -0.18), -0.05, 0.16), mat=m_glass)

    # Twin intertwined P2P helix signal beams between lenses
    for strand, mat, phase in [(0, m_cyan, 0.0), (1, m_violet, math.pi)]:
        pts = []
        for s in range(28):
            t = s / 27.0
            x = (ox - 0.68) + t * 1.36
            ang = t * math.pi * 4.0 + phase
            y = math.sin(ang) * 0.18
            z = 0.16 + math.cos(ang) * 0.18
            pts.append((x, y, z))
        add_curve_tube(f"Helix_{strand}", pts, radius=0.025, mat=mat)

    add_cyl("MWBase", r=1.22, d=0.12, loc=(ox, 0.05, -0.85), verts=48, mat=m_dark, bevel=0.02)
    render_to("meetwithtripathi.png")


def render_jmvtc_bill():
    """JMVTC Bill: Precision titanium GST invoice slab + glowing teal line bars + cargo route prism."""
    card_stage("#14B8A6", "#38BDF8")
    ox = 1.18
    m_dark = make_metal_obsidian("JB_Dark", "#213247", 0.24)
    m_slate = make_mat("JB_Slate", "#38BDF8", metallic=0.15, roughness=0.22, emission="#38BDF8", emission_strength=1.45)
    m_teal = make_glow("JB_Teal", "#14B8A6", 2.4)
    m_sky = make_glow("JB_Sky", "#0EA5E9", 2.5)

    # Upright angled ledger/invoice slab turned cleanly toward camera
    irot = (math.radians(-8), math.radians(8), math.radians(16))
    add_box("InvoiceSlab", (1.28, 0.16, 1.62), loc=(ox - 0.20, 0.06, 0.06), rot=irot, mat=m_dark, bevel=0.05)
    add_box("InvoiceBorder", (1.33, 0.03, 1.67), loc=(ox - 0.20, 0.06, 0.06), rot=irot, mat=m_teal, bevel=0.01)
    add_box("HeaderBar", (0.94, 0.06, 0.18), loc=(ox - 0.18, -0.05, 0.54), rot=irot, mat=m_teal, bevel=0.016)

    for r, w in enumerate([0.92, 0.72, 0.86, 0.58, 0.80]):
        offset_x = -(0.92 - w) * 0.45
        add_box(f"Row_{r}", (w, 0.06, 0.075),
                loc=(ox - 0.18 + offset_x, -0.05, 0.22 - r * 0.21),
                rot=irot, mat=m_sky if r == 4 else m_slate, bevel=0.012)

    # Geometric cargo cube + stamp ring cleanly positioned beside slab
    add_box("CargoCube", (0.48, 0.48, 0.48), loc=(ox + 0.92, -0.18, -0.44),
            rot=(math.radians(12), math.radians(14), math.radians(32)), mat=m_teal, bevel=0.04)
    add_torus("StampRing", major=0.33, minor=0.026, loc=(ox + 0.92, -0.16, 0.34),
              rot=(math.radians(74), math.radians(-18), 0), mat=m_sky)
    render_to("jmvtc-bill.png")


def render_java():
    """30 Days of Java: Stepped ascending 30-block learning staircase wrapping a warm amber OOP core."""
    card_stage("#F59E0B", "#FB7185")
    ox = 1.18
    m_dark = make_metal_obsidian("JV_Dark", "#2A2430", 0.22)
    m_amber = make_glow("JV_Amber", "#F59E0B", 2.2)
    m_coral = make_glow("JV_Coral", "#F43F5E", 2.1)

    for i in range(30):
        t = i / 29.0
        ang = t * math.pi * 2.5
        rad = 1.10 - t * 0.44
        bx = ox + math.cos(ang) * rad
        by = math.sin(ang) * rad * 0.72
        bh = 0.20 + t * 1.38
        mat = m_amber if i % 4 == 0 else (m_coral if i >= 24 else m_dark)
        add_box(f"Day_{i+1}", (0.19, 0.19, bh), loc=(bx, by, -0.92 + bh / 2),
                rot=(0, 0, ang), mat=mat, bevel=0.022, seg=2)

    add_box("OOPCore", (0.44, 0.44, 0.44), loc=(ox, 0.0, 0.76),
            rot=(math.radians(32), math.radians(24), math.radians(40)), mat=m_amber, bevel=0.04)
    render_to("java.png")


RENDERERS = {
    "avatar": render_avatar,
    "hero": render_hero,
    "echo": render_echo,
    "tricard": render_tricard,
    "musicckk": render_musicckk,
    "everything-ai": render_everything_ai,
    "kuber-vault": render_kuber_vault,
    "elex-vault": render_elex_vault,
    "meetwithtripathi": render_meetwithtripathi,
    "jmvtc-bill": render_jmvtc_bill,
    "java": render_java,
}


def main():
    only = parse_only()
    targets = [k for k in RENDERERS if only is None or k in only]
    print(f"[SKYHIDE 3D] Rendering {len(targets)} scene(s): {', '.join(targets)}")
    for k in targets:
        RENDERERS[k]()
    print("[SKYHIDE 3D] All renders complete.")


if __name__ == "__main__":
    main()
