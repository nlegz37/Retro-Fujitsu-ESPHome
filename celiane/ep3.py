import trimesh, numpy as np, sys
m = trimesh.load(sys.argv[1])
pts, fi = trimesh.sample.sample_surface_even(m, 100000, seed=3)
n = m.face_normals[fi]; orig = pts - n*1e-3
loc, ri, _ = m.ray.intersects_location(orig, -n, multiple_hits=False)
d = np.full(len(pts), np.inf); d[ri] = np.linalg.norm(loc-orig[ri], axis=1)
r = np.hypot(pts[:,0], pts[:,1]); z = pts[:,2]
zones = {"levres d'angle (r>24.5, z<2.4)": (r > 24.5) & (z < 2.4),
         "bord de jupe (r>25.5, 2.4<z<3.5)": (r > 25.5) & (z >= 2.4) & (z < 3.5),
         "pattes (|x|>18)": (np.abs(pts[:,0]) > 18) & (np.abs(pts[:,1]) < 6.3) & (z < 3)}
rest = np.ones(len(pts), bool)
for k, msk in zones.items():
    rest &= ~msk
    t = msk & (d < 1.0); print(f"{k:38s} pts<1mm={t.sum():5d}  min={d[t].min() if t.any() else 0:.2f}")
t = rest & (d < 1.0); print(f"{'reste':38s} pts<1mm={t.sum():5d}  min={d[t].min() if t.any() else 0:.2f}")
if t.any():
    from collections import Counter
    c = Counter(map(tuple, np.c_[np.round(pts[t]/2)*2].astype(int))); print(c.most_common(10))
