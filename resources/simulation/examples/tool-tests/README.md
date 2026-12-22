# Two independent engineering probes

Run in a fresh disposable directory to avoid replacing outputs. The scripts need no personal data and include no upstream solver code.

For the gas-only test, obtain [the upstream revision](https://github.com/ange-yaghi/engine-sim/tree/85f7c3b959a908ed5232ede4f1a4ac7eafe6b630) and run the probe with a Linux C++17 compiler. The probe writes CSV to stdout and performs the GCC compatibility edit only in a temporary copy.

```sh
sh probe.sh /path/to/engine-sim > reproduced.csv
diff probe.csv reproduced.csv
```

For the twin, use a Linux virtual environment. The script creates TOML, HDF5, JSON and CSV outputs in the current directory. It asserts equality of the first two traces and sensitivity of the third. The supplied CSV files are run 0 and run 2, with pressures in Pa, volumes in cubic metres and time in seconds. Run 1 had identical data to run 0. Run timings are host dependent.

```sh
python3.12 -m venv venv
venv/bin/python -m pip install aeolus1d==0.7.0 numba==0.67.0 llvmlite==0.49.0 numpy==2.3.5 scipy==1.17.0 h5py==3.16.0
mkdir reproduced
cd reproduced
../venv/bin/python ../aeolus_check.py
```

The examples provide numerical interface checks only. No actual engine was tested.
