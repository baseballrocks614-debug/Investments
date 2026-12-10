"""Gingerbread mouse paper-towel-holder topper (original character), multi-colour.
All sizes in mm. Change the parameters below and re-run: python3 make_mouse.py
Outputs one STL per colour (load together as one multi-part object) plus a combined STL.
"""
import math, numpy as np
from shapely.geometry import Point, LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
import manifold3d as m3d, trimesh

# ---------- parameters ----------
BODY_T    = 9.0    # body thickness
DETAIL_T  = 1.2    # raised icing / decoration height
STAKE_W   = 5.0    # stake width  (measure your holder's holes!)
STAKE_T   = 5.0    # stake thickness
STAKE_L   = 29.0   # stake length below feet (~1.15 in)
STAKE_GAP = 51.0   # stake centre-to-centre (~2.0 in)
ICING_W   = 2.2    # icing line width
RES = 64

def ell(cx, cy, rx, ry, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, RES), rx, ry)
    return affinity.translate(affinity.rotate(e, rot, origin=(0, 0)), cx, cy)
def cap(p, q, r): return LineString([p, q]).buffer(r, RES // 4)
def line(pts, w): return LineString(pts).buffer(w / 2, 8)
def mirror(g): return affinity.scale(g, -1, 1, origin=(0, 0))
def both(g): return unary_union([g, mirror(g)])
def wave(p, q, amp=1.6, n=2, w=ICING_W):
    """wavy icing line from p to q"""
    p, q = np.array(p, float), np.array(q, float); d = q - p
    nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    pts = [p + d * s + nrm * amp * math.sin(2 * math.pi * n * s) for s in np.linspace(0, 1, 40)]
    return line(pts, w)

# ---------- silhouette (origin = bottom centre of feet) ----------
leg   = cap((-13, 40), (-22, 10), 11)
arm   = cap((-20, 64), (-42, 71), 10.5)
ear   = ell(-18, 109, 9.5, 15, -22)          # tall oval ears, tilted out
torso = unary_union([ell(0, 50, 26, 25), box(-24, 30, 24, 70)])
head  = ell(0, 86, 23, 20)
t = np.linspace(0, 1.25 * math.pi, 40)       # curly tail on right hip
tail = LineString([(24 + 16 * s - 6 * math.sin(a), 30 - 6 * math.sin(a) + 8 * s)
                   for s, a in zip(t / t[-1], t)]).buffer(3.2, 12)
body = unary_union([both(leg), both(arm), both(ear), torso, head, tail])
body = body.buffer(3, RES // 4).buffer(-3, RES // 4)   # fillet neck/armpits
inside = body.buffer(-1.0)                              # keep decorations off the edge

# ---------- WHITE icing ----------
white = []
outline_in = body.buffer(-2.5, RES // 4)
white += [outline_in.difference(outline_in.buffer(-ICING_W, RES // 4))]   # piped outline
white += [both(wave((-35, 61), (-38, 76.5)))]                            # wrist cuffs
white += [both(wave((-30, 9), (-14, 12), amp=1.2))]                      # ankle cuffs
white += [both(wave((-31, 15), (-14, 18), amp=1.2))]
inner = ell(-18, 109, 9.5 - 4, 15 - 4, -22)
white += [both(inner.exterior.buffer(ICING_W / 2 - 0.2, 8))]             # inner-ear ring
smile = [(x, 77 + 0.07 * x * x) for x in np.linspace(-9, 9, 25)]
white += [line(smile, ICING_W)]
for a in (-10, 6):                                                        # whiskers
    r = math.radians(a)
    white += [both(line([(-7.5, 82), (-7.5 - 11 * math.cos(r), 82 + 11 * math.sin(r))], 1.4))]
eyes = both(ell(-7, 91.5, 2.8, 4.2))
nose = ell(0, 84, 4.0, 2.8)

# ---------- peppermint buttons ----------
green, red_mint, white_mint = [], [], []
for y in (51, 39):
    c = Point(0, y)
    green += [c.buffer(5.0, RES).difference(c.buffer(4.0, RES))]
    disk = c.buffer(4.0, RES)
    wedges = []
    for k in range(6):
        a0 = k * 60 + 10; a1 = a0 + 30
        arc = [(0 + 4.2 * math.cos(math.radians(a)), y + 4.2 * math.sin(math.radians(a)))
               for a in np.linspace(a0, a1, 8)]
        wedges.append(Polygon([(0, y)] + arc))
    w = unary_union(wedges).intersection(disk)
    w = unary_union([w, c.buffer(0.9, 16)])
    red_mint += [w]; white_mint += [disk.difference(w.buffer(0.01))]

# ---------- RED: cheeks + bow tie ----------
red = [both(Point(-11, 78).buffer(2.8, RES))]
lobe = unary_union([ell(-6.5, 66, 5.0, 4.0, 15), Polygon([(-1.5, 67.5), (-6, 63), (-6, 69)])])
red += [both(lobe), ell(0, 66, 2.0, 2.6)]
red += red_mint

white_all = unary_union(white + [eyes, nose] + white_mint)
red_all   = unary_union(red)
green_all = unary_union(green)
# make colours mutually exclusive, and keep on the body
white_all = white_all.difference(red_all.buffer(0.3)).difference(green_all).intersection(inside)
red_all   = red_all.difference(green_all).intersection(inside)
green_all = green_all.intersection(inside)

# ---------- stakes ----------
stakes = both(box(STAKE_GAP / 2 - STAKE_W / 2, -STAKE_L, STAKE_GAP / 2 + STAKE_W / 2, 6))

# ---------- extrude ----------
def ext(poly, h, z0=0):
    polys = [poly] if poly.geom_type == "Polygon" else [g for g in poly.geoms if g.geom_type == "Polygon"]
    out = None
    for p in polys:
        if p.area < 0.05: continue
        p = orient(p, 1.0)
        loops = [np.array(p.exterior.coords[:-1])] + [np.array(i.coords[:-1]) for i in p.interiors]
        s = m3d.Manifold.extrude(m3d.CrossSection(loops), h).translate((0, 0, z0))
        out = s if out is None else out + s
    return out
def save(man, name):
    m = man.to_mesh(); tm = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
    tm.export(name); return tm

parts = {
    "brown_body":  ext(body, BODY_T) + ext(stakes, STAKE_T),
    "white_icing": ext(white_all, DETAIL_T, BODY_T),
    "red_details": ext(red_all,   DETAIL_T, BODY_T),
    "green_mint":  ext(green_all, DETAIL_T, BODY_T),
}
for k, v in parts.items():
    tm = save(v, f"topper_{k}.stl"); print(k, "watertight:", tm.is_watertight)
allp = parts["brown_body"] + parts["white_icing"] + parts["red_details"] + parts["green_mint"]
tm = save(allp, "gingerbread_mouse_topper.stl")
b = tm.bounds
print("combined watertight:", tm.is_watertight, " size in:", np.round((b[1] - b[0]) / 25.4, 2))
