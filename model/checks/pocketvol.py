# Volume the four valve pockets take out of the piston crown, worked out from the figures in piston.part (not from the kernel), as a check on the change in chamber volume.
# Run:  python3 model/checks/pocketvol.py [<inlet gap> <exhaust gap> <inlet pocket diameter> [<exhaust pocket diameter>]] [project folder]
# With no sizes it takes them from piston.part; give sizes to try others. Everything else is read from piston.part.
import pathlib, math, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
import dims
nums = [float(a) for a in sys.argv[1:] if a.replace('.', '').isdigit()]; root = ([a for a in sys.argv[1:] if not a.replace('.', '').isdigit()] or [None])[0]
D = dims.piston(root)
g_in, g_ex, d_in = (nums + [D['in_gap'], D['ex_gap'], D['in_pocket_d']][len(nums):])[:3]; d_ex = nums[3] if len(nums) > 3 else D['ex_pocket_d']
comp_h, dome_h, dome_r, r, ramp, back, up, extra = (D[k] for k in ('comp_h', 'dome_h', 'dome_r', 'r', 'dome_ramp', 'pocket_back', 'pocket_up', 'pocket_extra'))
su, cu = math.sin(math.radians(D['valve_angle'])), math.cos(math.radians(D['valve_angle']))
h = 0.1
xs = np.arange(-38 + h/2, 38, h); zs = np.arange(22 + h/2, 30, h)
X, Y, Z = np.meshgrid(xs, xs, zs, indexing='ij')
rho = np.hypot(X, Y)
top = np.where(rho <= dome_r, comp_h + dome_h, np.where(rho <= dome_r + ramp, comp_h + dome_h*(dome_r + ramp - rho)/ramp, comp_h))
solid = (rho <= r) & (Z <= top)
cut = np.zeros(solid.shape, bool)
for x0, y0, ay, g, d in ((D['in_x'], D['in_y'], -su, g_in, d_in), (-D['in_x'], D['in_y'], -su, g_in, d_in), (D['ex_x'], D['ex_y'], su, g_ex, d_ex), (-D['ex_x'], D['ex_y'], su, g_ex, d_ex)):
    ox, oy, oz = x0, y0 + back*ay, comp_h + up + back*cu      # the pocket frame's origin; its axis is (0, ay, cu)
    px, py, pz = X - ox, Y - oy, Z - oz
    ax = py*ay + pz*cu
    rad = np.sqrt(px**2 + (py - ax*ay)**2 + (pz - ax*cu)**2)
    cut |= (ax <= 0) & (ax >= -(g + extra)) & (rad <= d/2)
print('inlet gap %.2f, exhaust gap %.2f, inlet pocket %.1f mm, exhaust pocket %.1f mm: pockets take %.3f cc out of the crown (0.1 mm grid, calculated from the drawn figures)' % (g_in, g_ex, d_in, d_ex, (solid & cut).sum()*h**3/1000))
