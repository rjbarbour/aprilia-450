# Pictures of the depth grid from thick.py: one yz slice per x, coloured by depth below the nearest surface
import pathlib, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
body = sys.argv[1]; tag = sys.argv[2]; out = sys.argv[3]; step = 2.5
sgn = 1 if body == 'case_left' else -1
xs = np.arange(step/2, 96, step)*sgn; ys = np.arange(-152 + step/2, 230, step); zs = np.arange(-102 + step/2, 188, step)
d = np.load(paths.scratch('thick_%s_%s.txt.npy' % (body, tag))); depth = np.where(d < 0, -d, np.nan)
want = [6, 16, 26, 36, 46, 54, 59, 66, 76]
fig, axs = plt.subplots(3, 3, figsize=(21, 15))
for a, xv in zip(axs.ravel(), want):
    i = int(np.argmin(np.abs(np.abs(xs) - xv)))
    im = a.imshow(depth[i].T, origin='lower', extent=[ys[0]-step/2, ys[-1]+step/2, zs[0]-step/2, zs[-1]+step/2], vmin=0, vmax=12, cmap='turbo')
    a.set_title('%s x = %.0f' % (body, xs[i])); a.set_xticks(range(-150, 231, 25)); a.set_yticks(range(-100, 190, 25)); a.grid(alpha=.35, lw=.5); a.tick_params(labelsize=7)
fig.colorbar(im, ax=axs, shrink=.6, label='depth below surface, mm (wall = 2 x)')
fig.savefig(out, dpi=70, bbox_inches='tight')
