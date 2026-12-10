"""Gingerbread mouse paper-towel-holder topper (original character).
All sizes in mm. Change the parameters below and re-run: python3 make_mouse.py
"""
import math, numpy as np
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import affinity
import manifold3d as m3d, trimesh

# ---------- parameters (measured from photos) ----------
BODY_T    = 9.0    # body thickness
DETAIL_T  = 1.2    # raised icing height
STAKE_W   = 5.0    # stake width  (measure your holder's holes!)
STAKE_T   = 5.0    # stake thickness
STAKE_L   = 29.0   # stake length below feet (~1.15 in)
STAKE_GAP = 51.0   # stake centre-to-centre (~2.0 in)
RES = 64

def ell(cx, cy, rx, ry, rot=0):
    e = affinity.scale(Point(0, 0).buffer(1, RES), rx, ry)
    return affinity.translate(affinity.rotate(e, rot, origin=(0, 0)), cx, cy)
def cap(p, q, r): return LineString([p, q]).buffer(r, RES // 4)
def line(pts, w): return LineString(pts).buffer(w / 2, 8)
def mirror(g): return affinity.scale(g, -1, 1, origin=(0, 0))
def both(g): return unary_union([g, mirror(g)])

# ---------- silhouette (origin = bottom centre of feet) ----------
leg   = cap((-13, 40), (-22, 10), 11)
arm   = cap((-20, 64), (-42, 71), 10.5)
ear   = ell(-18, 109, 9.5, 15, -22)          # tall oval ears, tilted out
torso = unary_union([ell(0, 50, 26, 25), box(-24, 30, 24, 70)])
head  = ell(0, 86, 23, 20)
t = np.linspace(0, 1.25 * math.pi, 40)        # curly tail on right hip
tail = LineString([(24 + 16 * s - 6 * math.sin(a), 30 - 6 * math.sin(a) + 2 * s * 4)
                   for s, a in zip(t / t[-1], t)]).buffer(3.2, 12)
body = unary_union([both(leg), both(arm), both(ear), torso, head, tail])
body = body.buffer(3, RES // 4).buffer(-3, RES // 4)   # fillet neck/armpits

# ---------- raised icing details ----------
d = []
d += [both(ell(-8, 91, 3.2, 3.6))]                       # eyes
d += [ell(0, 83, 4.2, 3.0)]                              # nose
smile = [(x, 76 + 0.06 * x * x) for x in np.linspace(-7, 7, 15)]
d += [line(smile, 1.6)]
for a in (-12, 0, 12):                                   # whiskers
    r = math.radians(a)
    d += [both(line([(-6, 81), (-6 - 15 * math.cos(r), 81 + 15 * math.sin(r))], 1.2))]
inner = ell(-18, 109, 9.5 - 3.2, 15 - 3.2, -22)
d += [both(inner.exterior.buffer(0.7, 8))]               # inner-ear icing ring
bow = Polygon([(0, 67), (-10, 72), (-10, 62)])           # bow tie
d += [both(bow), Point(0, 67).buffer(2.6, 24)]
d += [Point(0, y).buffer(3.4, 32) for y in (53, 41)]     # buttons
def zig(x0, x1, y, amp=2.2, n=4, vertical=False):
    xs = np.linspace(x0, x1, 2 * n + 1)
    pts = [(xx, y + (amp if i % 2 else -amp)) for i, xx in enumerate(xs)]
    return line(pts, 1.3)
d += [both(affinity.translate(affinity.rotate(zig(-6, 6, 0), 75), -40, 70))]  # wrist icing
d += [both(affinity.translate(affinity.rotate(zig(-7, 7, 0), -15), -20, 14))]  # ankle icing
details = unary_union(d).intersection(body.buffer(-1.5))

# ---------- stakes ----------
stakes = both(box(STAKE_GAP / 2 - STAKE_W / 2, -STAKE_L, STAKE_GAP / 2 + STAKE_W / 2, 6))

# ---------- extrude ----------
def ext(poly, h, z0=0):
    polys = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    out = None
    for p in polys:
        p = orient(p, 1.0)
        loops = [np.array(p.exterior.coords[:-1])] + [np.array(i.coords[:-1]) for i in p.interiors]
        cs = m3d.CrossSection(loops)
        s = m3d.Manifold.extrude(cs, h).translate((0, 0, z0))
        out = s if out is None else out + s
    return out
solid = ext(body, BODY_T) + ext(details, DETAIL_T, BODY_T) + ext(stakes, STAKE_T)
mesh = solid.to_mesh()
tm = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
tm.export("gingerbread_mouse_topper.stl")
b = tm.bounds
print("watertight:", tm.is_watertight, " size mm:", np.round(b[1] - b[0], 1),
      " in:", np.round((b[1] - b[0]) / 25.4, 2))
