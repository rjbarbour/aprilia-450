"""Reproducible, synthetic linear bar benchmark. No vehicle measurements.
Run from this resource directory: python3 examples/ai_benchmark.py > result.json
NumPy and SciPy, one BLAS thread. Peak stress here means max absolute axial
section stress on a fixed mesh, not local 3-D stress or fatigue life.
"""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import json, platform, sys, time, resource
import numpy as np
import scipy
from scipy.linalg import solveh_banded
from scipy.interpolate import RBFInterpolator, RegularGridInterpolator

n = 128
dx = .12 / n
x = (np.arange(n) + .5) / n
E = 210e9
rho = 7800.

def shape(t, step=False):
    a = 1e-4 * (1 + t * (2*x-1))
    if step:
        a[48:56] *= .50
    return a

def fe(case, step=False):
    """Clamped left end, consistent nodal loads, stiffness in lower band storage."""
    t, f, a = case
    A = shape(t, step)
    k = E * A / dx
    M = np.zeros((2, n))
    M[0] = k
    M[0,:-1] += k[1:]
    M[1,:-1] = -k[1:]
    b = .5 * A * dx * rho * (a * 1e4)
    F = b.copy()
    F[:-1] += b[1:]
    F[-1] += f * 1e3
    u = solveh_banded(M, F, lower=True)
    return E * np.diff(u, prepend=0.) / dx / 1e6

def balance(case, step=False):
    """Exact elimination of nodal displacements for this statically determinate bar."""
    t, f, a = case
    A = shape(t, step)
    body = A * dx * rho * (a * 1e4)
    return (f*1e3 + np.cumsum(body[::-1])[::-1] - .5*body) / A / 1e6

def batch(fn, cases, step=False):
    return np.array([fn(i, step) for i in cases])

def norm(cases):
    return cases / np.array([.5, 20., 4.])

def timed(func, reps=1):
    start = time.perf_counter()
    for _ in range(reps):
        last = func()
    return (time.perf_counter()-start) / reps, last

def us(fn):
    fn()
    return round(float(np.median([timed(fn,500)[0] for _ in range(5)]))*1e6, 3)

def peak_errors(y, z):
    p, q = (np.max(np.abs(x), axis=1) for x in (y,z))
    e = 100 * np.abs(q-p) / p
    return dict(median_pct=float(np.median(e)), p95_pct=float(np.quantile(e,.95)),
                max_pct=float(max(e)), count_over_5pct=int((e>5).sum()))

def main():
    # f in kN, a in 10,000 m/s². Geometry parameter t is dimensionless.
    axes = [np.linspace(-.5,.5,9), np.linspace(5,20,5), np.linspace(-4,4,5)]
    train = np.stack(np.meshgrid(*axes, indexing='ij'), axis=-1).reshape(-1,3)
    label_s, y = timed(lambda: batch(fe, train))
    fit_s, rbf = timed(lambda: RBFInterpolator(norm(train), y, kernel='thin_plate_spline'))
    grid_s, grid = timed(lambda: RegularGridInterpolator(axes, y.reshape(9,5,5,n), bounds_error=False, fill_value=None))
    data = {'seed':450,'element_count':n,'training_cases':len(y),'training_labels_bytes':int(y.nbytes),
        'python':sys.version.split()[0],'machine':platform.machine(),'numpy':np.__version__,'scipy':scipy.__version__,
        'training_seconds':dict(labels=label_s, rbf=fit_s, grid=grid_s),
        'errors':{},'latency_us':{}}
    rng = np.random.default_rng(450)
    for name, lo, hi in [('interpolation',[-.5,5,-4],[.5,20,4]),
                         ('unseen_taper',[.55,5,-4],[.75,20,4]),
                         ('unseen_acceleration',[-.5,5,5],[.5,20,7]),
                         ('hidden_step',[-.5,5,-4],[.5,20,4])]:
        c = rng.uniform(lo,hi,(500,3))
        step = name == 'hidden_step'
        ref = batch(fe,c,step)
        pred = batch(balance,c,step)
        np.testing.assert_allclose(pred,ref,rtol=1e-8,atol=1e-7)
        data['errors'][name] = {method:peak_errors(ref,z) for method,z in
            [('balance',pred),('rbf',rbf(norm(c))),('grid',grid(c))]}
        if name=='interpolation':
            data['latency_us']={'fe':us(lambda:fe(c[0])), 'balance':us(lambda:balance(c[0])),
              'rbf':us(lambda:rbf(norm(c[:1]))), 'grid':us(lambda:grid(c[:1]))}
    data['peak_process_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform=='darwin' else 1024)
    print(json.dumps(data, indent=2))

if __name__=='__main__':
    main()
