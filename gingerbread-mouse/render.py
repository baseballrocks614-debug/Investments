import trimesh, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
cols = {"brown_body": (0.60, 0.36, 0.18), "white_icing": (0.97, 0.96, 0.93),
        "red_details": (0.85, 0.22, 0.15), "green_mint": (0.35, 0.75, 0.40)}
L = np.array([0.3, -0.4, 0.85]); L /= np.linalg.norm(L)
fig = plt.figure(figsize=(8, 10), dpi=130)
for k, (el, az) in enumerate([(90, -90)]):
    ax = fig.add_subplot(1, 1, k + 1, projection="3d")
    for name, c in cols.items():
        m = trimesh.load(f"topper_{name}.stl")
        sh = np.clip(m.face_normals @ L, 0.15, 1)[:, None]
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.array(c) * (0.5 + 0.5 * sh), edgecolor="none"))
    ax.set_xlim(-60, 60); ax.set_ylim(-30, 125); ax.set_zlim(-70, 80)
    ax.view_init(el, az); ax.set_box_aspect((120, 155, 150)); ax.axis("off")
plt.tight_layout(); plt.savefig("preview.png")
