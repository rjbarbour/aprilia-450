# Pictures of the head cut along its ports: grey is metal, white is open. Run after a plain build: python3 model/checks/portslice.py OUT.png [project folder]
import pathlib, sys, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]; root = sys.argv[2] if len(sys.argv) > 2 else str(paths.PROJECT)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
cuts = [('Inlet, cut through both branches and the face bore', [0, -53.9, 39.0], [1, 0, 0], unit([0, -39.8, 26.9]), 36, 62),
        ('Inlet, cut down the middle of branch a (x about 13)', [13, -53.9, 39.0], unit([0, 39.8, -26.9]), unit([0, 26.9, 39.8]), 62, 36),
        ('Exhaust, cut through both branches and the face bore', [4, 37, 17.2], unit([0.93, -0.36, 0]), unit([0.36, 0.93, 0.03]), 34, 36),
        ('Exhaust, cut down the middle of branch b', [-8, 30, 14], unit([0.25, 0.97, 0]), [0, 0, 1], 34, 22)]
g = 0.2; fig, ax = plt.subplots(2, 2, figsize=(13, 11))
for a, (title, o, e1, e2, h1, h2) in zip(ax.ravel(), cuts):
    u = np.arange(-h1, h1 + g / 2, g); v = np.arange(-h2 / 1.6, h2 + g / 2, g); U, V = np.meshgrid(u, v, indexing='ij')
    pts = np.array(o) + U[..., None] * np.array(e1) + V[..., None] * np.array(e2); f = paths.scratch('portslice.txt'); np.savetxt(f, pts.reshape(-1, 3), fmt='%.3f')
    paths.probe(f, root, '--only', 'head.part')
    d = np.loadtxt(f + '.out')[:, 0].reshape(U.shape)
    a.imshow((d < 0).T, origin='lower', extent=[u[0], u[-1], v[0], v[-1]], cmap='Greys', vmin=0, vmax=2); a.set_title(title, fontsize=10); a.set_aspect('equal'); a.set_xlabel('mm'); a.grid(alpha=0.2)
plt.tight_layout(); plt.savefig(out, dpi=80)
