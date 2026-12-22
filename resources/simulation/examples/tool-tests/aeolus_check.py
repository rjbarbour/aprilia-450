"""Run unmodified aeolus1d 0.7.0 case 50 twice, then a 720-degree asymmetric variant. Fresh directory recommended."""
import sys, time, resource, subprocess, importlib.metadata as md
from pathlib import Path
import numpy as np
import h5py
assert md.version("aeolus1d")=="0.7.0"
example=Path(md.distribution("aeolus1d").locate_file('aeolus1d/examples/50_two_cyl_engine.toml'))
original=example.read_text()
for i in [0,1,2]:
    case=original if i<2 else original.replace('t_end = 0.04\n','t_end = 0.06666666666666667\n').replace('= 360.0      # cyl2','= 270.0      # cyl2')
    # Case 2 overrides any example comments on the phase and duration. No combustion.
    Path('input.toml').write_text(case)
    out=f"twin{i}.h5"
    start=time.monotonic()
    subprocess.run([str(Path(sys.executable).with_name('aeolus1d')),'run','input.toml','--out',out,'--trace-dt','0.0001','--no-progress'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
    print(i,time.monotonic()-start,'seconds. Maximum child RSS so far (KiB on Linux)',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    with h5py.File(out) as h:
        t=h['time_series/t'][:]
        j=h['time_series/junctions']
        data=np.column_stack([t]+[j[f'junction_0{n}/{k}'][:] for n in (2,3) for k in ('p','V')])
        assert np.all(np.isfinite(data)) and np.all(data[:,1:]>0)
        if i==0: first=data
        if i==1: np.testing.assert_array_equal(data,first)
        if i==2:
            assert abs(data[0,4]-first[0,4]) > 1e-5
            assert abs(data[0,2]-first[0,2]) < 1e-10
            assert 719 < t[-1]*1800*6 <= 720.01
        np.savetxt(f"twin{i}.csv",data,delimiter=",",header='time_s,p1_Pa,V1_m3,p2_Pa,V2_m3',comments='')
        print('samples',len(t),'final angle',t[-1]*1800*6,'initial volumes',data[0,[2,4]])
