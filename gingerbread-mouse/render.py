import trimesh, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
m = trimesh.load("gingerbread_mouse_topper.stl")
fig = plt.figure(figsize=(12, 7), dpi=110)
for k, (el, az) in enumerate([(90, -90), (35, -60)]):
    ax = fig.add_subplot(1, 2, k + 1, projection="3d")
    tri = m.vertices[m.faces]
    n = m.face_normals; light = np.array([0.3, -0.4, 0.85]); light /= np.linalg.norm(light)
    sh = np.clip(n @ light, 0.15, 1)[:, None]
    base = np.array([0.62, 0.40, 0.22]); col = base * (0.45 + 0.55 * sh)
    top = m.triangles_center[:, 2] > 9.05
    col[top] = np.array([0.97, 0.95, 0.9]) * (0.6 + 0.4 * sh[top])   # icing color
    ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolor="none"))
    b = m.bounds; c = b.mean(0); r = (b[1] - b[0]).max() / 2
    ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
    ax.view_init(el, az); ax.set_box_aspect((1, 1, 1)); ax.axis("off")
plt.tight_layout(); plt.savefig("preview.png")
