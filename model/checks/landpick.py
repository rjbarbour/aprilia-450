import pathlib, numpy as np, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import paths
from scipy import ndimage as ni
ys = np.arange(-150, 232, 1.0); zs = np.arange(-102, 190, 1.0)
L = np.load(paths.scratch('land_case_left.npy')); R = np.load(paths.scratch('land_case_right.npy'))
def disk(r):
    k = int(np.ceil(r)); a, b = np.mgrid[-k:k+1, -k:k+1]; return (a*a + b*b) <= r*r
def feas(RL, RR):
    ok = np.ones(L.shape[1:], bool)
    for i in range(10): ok &= ni.binary_erosion(L[i] < 0, disk(RL), border_value=0)
    floor = ni.binary_erosion(L[10] < 0, disk(RL), border_value=0) | ni.binary_erosion(L[10] > 0, disk(RL), border_value=1)
    chest = ni.binary_erosion(L[11] > 0, disk(RL), border_value=1)
    ok &= floor & chest
    for i in range(6): ok &= ni.binary_erosion(R[i] < 0, disk(RR), border_value=0)
    return ok
if __name__ == '__main__':
    ok = feas(float(sys.argv[1]), float(sys.argv[2]))
    land = (L[0] < 0) & (R[0] < 0)
    inchest = L[10] < 0
    step = 3
    for k in range(len(zs) - 1, -1, -step):
        row = ''
        for j in range(0, len(ys), step):
            c = ' '
            if land[j, k]: c = '.'
            if ok[j:j+step, k-step+1 if k-step+1 > 0 else 0:k+1].any(): c = 'O' if inchest[j, k] else 'X'
            row += c
        if row.strip(): print('%5.0f %s' % (zs[k], row))
    print('      ' + ''.join(('%-10d' % ys[j]) for j in range(0, len(ys), 10*step))[:len(ys)//step])
